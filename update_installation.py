"""Qt-free signed update installation engine shared by GUI and CLI.

The release is downloaded and authenticated by signed_updates before any
project file is changed. Existing conflict, protection, backup and rollback
checks are retained from the established updater path.
"""

def _installer_private(name):
    # Windows may expose WSL links as unreadable reparse points (WinError 1920).
    # Exclude the owner directory by name before stat, resolve or traversal.
    folded = name.casefold().rstrip(" .")
    return folded in {"cam-verwaltung", "receiver-praxis", ".installer-backups", ".installer-state", ".venv-win"} or folded.startswith(".venv-stage-")


def _retain_previous_backup(path):
    """Keep the original ZIP independently before replacing the current snapshot."""
    import hashlib
    import os
    import stat
    import tempfile
    from pathlib import Path

    def regular(p):
        state = p.lstat()
        if not stat.S_ISREG(state.st_mode) or getattr(state, "st_file_attributes", 0) & 0x400:
            raise OSError(f"Unsafe backup file: {p}")
        return state

    def checksum(p, output=None):
        result = hashlib.sha256()
        with p.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                result.update(block)
                if output is not None:
                    output.write(block)
        return result.hexdigest()

    try:
        original = regular(path)
    except FileNotFoundError:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix="previous-", suffix=".zip",
                                     delete=False) as out:
        previous = Path(out.name)
        try:
            expected = checksum(path, out)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            out.close()
            previous.unlink(missing_ok=True)
            raise
    current = regular(path)
    if (not os.path.samestat(original, current) or original.st_mtime_ns != current.st_mtime_ns
            or original.st_size != current.st_size or checksum(previous) != expected):
        raise OSError("Backup verification failed")


def _update_text(translator, language, key, **kwargs):
    if translator is not None:
        return translator(language, key, **kwargs)
    text = key.replace("_", " ").capitalize()
    if kwargs:
        text += ": " + ", ".join(f"{name}={value}" for name, value in kwargs.items())
    return text

def remove_retired_build_files():
    """3.0.8 protects these two files from the normal delta deletion list."""
    import hashlib
    import json
    import os
    import stat
    import sys
    import tempfile
    from datetime import datetime
    from pathlib import Path
    from platform_services import AppPaths

    project = Path(__file__).resolve().parent
    folder = project / "speedy_oscam_build"
    try:
        directory = folder.lstat()
    except FileNotFoundError:
        return
    except OSError as exc:
        print(f"[Update 3.0.9] {exc}", file=sys.stderr)
        return
    if not stat.S_ISDIR(directory.st_mode) or getattr(directory, "st_file_attributes", 0) & 0x400:
        return

    original_files = {
        "run_speedy.py":
            '3994417574217b2ab8fedc6fbe1b248576d5a027e24775bd138bb880eec7d05c',
        "speedy-installer.pyz":
            '5e9ba5730230ec61e69cb5d93d26e20fb9ff2c1095d668ac31e9ba02d9798a7f',
    }

    paths = AppPaths.discover(project)
    log = None
    try:
        for config in (project / "config.json", paths.config_file):
            if not os.path.lexists(config):
                continue
            info = config.lstat()
            if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                return
            settings = json.loads(config.read_text(encoding="utf-8-sig"))
            if not isinstance(settings, dict):
                return
            for key in ("s3_custom_path", "s4_custom_path", "ncam_custom_path"):
                value = settings.get(key)
                if value:
                    custom = (project / Path(value.strip()).expanduser()).resolve()
                    if folder.is_relative_to(custom) or custom.is_relative_to(folder):
                        return

        for name, digest in original_files.items():
            target = folder / name
            try:
                info = target.lstat()
            except FileNotFoundError:
                continue
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                    or getattr(info, "st_file_attributes", 0) & 0x400):
                continue
            checksum = hashlib.sha256()
            with target.open("rb") as source:
                if not os.path.samestat(info, os.fstat(source.fileno())):
                    continue
                for chunk in iter(lambda: source.read(65536), b""):
                    checksum.update(chunk)
            if checksum.hexdigest() != digest:
                continue

            if log is None:
                paths.log_dir.mkdir(parents=True, exist_ok=True)
                log = tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", dir=paths.log_dir, delete=False,
                    prefix="update-3.0.9-", suffix=".log",
                )
            current = target.lstat()
            if (not os.path.samestat(directory, folder.lstat())
                    or not os.path.samestat(info, current)
                    or current.st_nlink != 1 or current.st_size != info.st_size
                    or current.st_mtime_ns != info.st_mtime_ns
                    or current.st_ctime_ns != info.st_ctime_ns):
                continue
            target.unlink()
            print(datetime.now().isoformat(), "Removed", target, "SHA256", digest,
                  file=log, flush=True)

        if log and os.path.samestat(directory, folder.lstat()) and not any(folder.iterdir()):
            folder.rmdir()
            print(datetime.now().isoformat(), "Removed empty directory", folder, file=log)
    except (OSError, RuntimeError, TypeError, ValueError, AttributeError) as exc:
        print(f"[Update 3.0.9] {exc}", file=log or sys.stderr)
    finally:
        if log:
            log.close()


def install_verified_release(project_dir, latest_version, current_version, language,
                           protected_dirs, protected_files, custom_keys,
                           update_progress, report_failure, report_log, checkpoint, text=None):
    """Verify and install files without accessing any GUI object."""
    import json
    import os
    import shutil
    import stat
    import tempfile
    import time
    import zipfile
    from io import BytesIO
    from pathlib import Path, PurePosixPath

    config_file = project_dir / "config.json"

    # Einheitliche Pfadbehandlung, insbesondere unter Windows.
    def normalized_path(path):
        return os.path.normcase(
            os.path.abspath(os.fspath(path))
        )

    project_norm = normalized_path(project_dir)

    def is_inside(path, parent):
        """True, wenn path gleich parent ist oder darunter liegt."""
        try:
            return os.path.commonpath(
                [normalized_path(path), normalized_path(parent)]
            ) == normalized_path(parent)
        except (ValueError, OSError):
            return False

    # --------------------------------------------------
    # 2. Konfigurierte Ordner sicher ermitteln
    # --------------------------------------------------
    from platform_services import AppPaths, PlatformServiceError, default_build_paths, read_regular_file_nofollow
    from version_metadata import check_version_files, read_marker

    def protected_folders(config):
        protected_custom_paths = []
        if not isinstance(config, dict):
            raise ValueError(
                _update_text(text, language, "config_invalid_object")
            )

        for key in custom_keys:
            value = config.get(key)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    _update_text(text, language, "config_missing_value", config_key=key)
                )

            custom_path = Path(value.strip()).expanduser()

            if not custom_path.is_absolute():
                custom_path = project_dir / custom_path

            custom_path = custom_path.resolve()

            # Projektordner selbst und übergeordnete Ordner ablehnen.
            if normalized_path(custom_path) == project_norm:
                raise ValueError(
                    _update_text(text, language, "config_project_folder", config_key=key)
                )

            if is_inside(project_dir, custom_path):
                raise ValueError(
                    _update_text(text, language, "config_parent_folder", config_key=key, custom_path=custom_path)
                )

            # Externe Build-Verzeichnisse sind erlaubt.
            # Sie bleiben durch is_protected() vollständig geschützt.
            for existing_path in protected_custom_paths:
                if (
                    is_inside(custom_path, existing_path)
                    or is_inside(existing_path, custom_path)
                ):
                    raise ValueError(
                        _update_text(text, language, "config_overlapping_folders", custom_path=custom_path, existing_path=existing_path)
                    )

            protected_custom_paths.append(custom_path)

        if len(protected_custom_paths) != 3:
            raise ValueError(
                _update_text(text, language, "config_distinct_folders")
            )

        return protected_custom_paths

    # Legacy installations keep config.json in the project. Since 2.7 the
    # per-user configuration stays outside the application and its backup ZIP.
    # If both exist, protect the union, with the original checks on each set.
    def read_configs():
        profile = AppPaths.discover(project_dir).config_file
        result = {}
        for path in (config_file, profile):
            # A dangling link, junction or inaccessible profile is not a fresh profile.
            for parent in reversed(path.parents):
                try:
                    info = parent.lstat()
                except FileNotFoundError:
                    break
                if not stat.S_ISDIR(info.st_mode) or (
                    getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
                ):
                    raise PlatformServiceError(str(parent))
            try:
                path.lstat()
            except FileNotFoundError:
                continue
            result[path] = read_regular_file_nofollow(path)
        return result

    try:
        configs = read_configs()
        # Keep the actual absence as our transaction snapshot. Never create
        # settings on behalf of the user or mask a broken existing profile.
        settings = [json.loads(data.decode("utf-8-sig")) for data in configs.values()]
        protected_custom_paths = [
            folder for config in (settings or [default_build_paths()])
            for folder in protected_folders(config)
        ]
    except (OSError, ValueError, TypeError, PlatformServiceError) as exc:
        report_failure(
            _update_text(text, language, "config_error_title"),
            _update_text(text, language, "config_error_detail", error=exc),
        )
        return False

    # --------------------------------------------------
    # 3. Zentrale Schutzprüfung für Backup und Update
    # --------------------------------------------------
    def is_protected(path, *, for_backup=False, verified_version=False):
        path = Path(path)

        try:
            relative = path.relative_to(project_dir)
        except ValueError:
            return True

        # Geschützte Standardordner überall im relativen Pfad.
        if any(_installer_private(part) for part in relative.parts):
            return True
        # Geschützte Standardordner und alle Ordner mit s3 oder s4
        # im Namen schützen – sowohl beim Backup als auch beim Update.
        protected_dir_names = {
            name.casefold() for name in protected_dirs
        }

        if any(
            (part.casefold().rstrip(' .') in {
                "speedy_oscam_build",
                "speedy_bootstrap",
            } or part.casefold().rstrip(' .').startswith('.speedy-provision-'))
            for part in relative.parts
        ):
            return True

        if any(
            part.casefold() in protected_dir_names
            or "s3" in part.casefold()
            or "s4" in part.casefold()
            for part in relative.parts[:-1]
        ):
            return True

        # Die drei konfigurierten Ordner samt Inhalt schützen.
        for custom_path in protected_custom_paths:
            if is_inside(path, custom_path):
                return True

        # Bestimmte Dateien nicht sichern oder überschreiben.
        # config.json wird beim Update geschützt, aber im Backup gesichert.
        protected_file_names = {
            name.casefold() for name in protected_files
        }

        protected_file_names.update(("config.json", "github_upload_config.json"))
        if not for_backup and relative.parts[0] != "oscam_patch_addons" and (
                path.name.casefold().endswith((".patch", ".patch.alt", ".altpatch", ".diff"))):
            return True

        if for_backup:
            protected_file_names.discard("config.json")
            protected_file_names.discard("github_upload_config.json")

        # The signed top-level version marker is updated and backed up as
        # part of the transaction. It stays protected from deletion lists.
        if relative.as_posix() == "version.txt" and (for_backup or verified_version):
            return False

        if path.name.casefold() in protected_file_names:
            return True

        # INI-Dateien grundsätzlich erhalten.
        if path.suffix.casefold() == ".ini":
            return True

        return False

    try:
        from signed_updates import (
            DELETION_MEMBER, matching_deletion, read_deletions,
        )
        from application_services import SignedUpdateService, ConflictPolicyService
        update_service = SignedUpdateService()
        conflict_service = ConflictPolicyService()

        def check_installed_version():
            check_version_files(read_marker(project_dir / "version.txt"),
                                read_marker(project_dir / "paths.py"), current_version)

        check_installed_version()
        download_label = _update_text(text, language, "progress_download")
        update_progress(5, download_label)
        previous_mib = -1

        def download_progress(received, total):
            nonlocal previous_mib
            mib = received // (1024 * 1024)
            if mib == previous_mib:
                return
            previous_mib = mib
            size = f"{received / (1024 * 1024):.1f} MiB"
            if total:
                size += f" / {total / (1024 * 1024):.1f} MiB"
            update_progress(5 + min(2, 2 * received // total) if total else 5,
                            f"{download_label} ({size})")
        update_archive = update_service.download_verified_update(
            current_version, latest_version,
            allow_delta=True, progress=download_progress, checkpoint=checkpoint,
        )
        with zipfile.ZipFile(BytesIO(update_archive), "r") as archive:
            deletions = read_deletions(archive, installed_version=current_version)
            from signed_updates import PACKAGE_ROOT, RELEASE_PUBLIC_KEY

            # Keep the verified marker bytes even when latest_version was
            # discovered during the download. Check the actual installed pair
            # before committing the transaction.
            expected_markers = {
                name: archive.read(f"{PACKAGE_ROOT}/{name}")
                for name in ("version.txt", "paths.py")
            }
            conflict_service.verify_update_rules(project_dir, archive, PACKAGE_ROOT + "/", deletions,
                                                 RELEASE_PUBLIC_KEY)
        pending_deletions = []
        for name, digest in deletions.items():
            target = matching_deletion(project_dir, name, digest, is_protected)
            if target is not None:
                pending_deletions.append((name, digest, target))

        if configs != read_configs():
            raise RuntimeError(_update_text(text, language, "config_error_title"))
        update_progress(8, _update_text(text, language, "progress_zip_check"))
    except Exception as error:
        report_failure(
            _update_text(text, language, "update_error_title"),
            _update_text(text, language, "update_failed_detail", error=error),
        )
        return False

    # --------------------------------------------------
    # 5. Dauerhaftes Backup sicher erstellen
    # --------------------------------------------------
    from paths import project_backup_dir
    persistent_backup_dir = project_backup_dir(project_dir)
    persistent_backup_zip = persistent_backup_dir / "backup.zip"
    backup_temp_zip = None

    try:
        checkpoint()
        persistent_backup_dir.mkdir(parents=True, exist_ok=True)
        backup_info = persistent_backup_dir.lstat()
        if not stat.S_ISDIR(backup_info.st_mode) or getattr(backup_info, "st_file_attributes", 0) & 0x400:
            raise OSError("Unsafe backup directory")

        fd, backup_temp_name = tempfile.mkstemp(
            prefix="backup.",
            suffix=".tmp.zip",
            dir=persistent_backup_dir,
        )
        os.close(fd)

        backup_temp_zip = Path(backup_temp_name)

        # os.walk mit topdown=True ist entscheidend:
        # Geschützte Verzeichnisse werden aus dirs entfernt,
        # bevor os.walk diese Verzeichnisse betreten kann.
        with zipfile.ZipFile(
            backup_temp_zip,
            mode="w",
            compression=zipfile.ZIP_DEFLATED,
        ) as backup_archive:

            def backup_walk_error(error):
                raise error

            for root, dirs, files in os.walk(
                project_dir,
                topdown=True,
                onerror=backup_walk_error,
                followlinks=False,
            ):
                root_path = Path(root)

                filtered_dirs = []

                for dirname in dirs:
                    if _installer_private(dirname):
                        continue
                    candidate = root_path / dirname
                    # Alle Ordner ausschließen, deren Name s3 oder s4 enthält.
                    dirname_lower = dirname.casefold()

                    if "s3" in dirname_lower or "s4" in dirname_lower:
                        continue
                    # Standardordner ausschließen.
                    if dirname.casefold() in {
                        name.casefold() for name in protected_dirs
                    }:
                        continue

                    # Konfigurierte Ordner vor dem Betreten ausschließen.
                    if any(
                        normalized_path(candidate)
                        == normalized_path(custom_path)
                        for custom_path in protected_custom_paths
                    ):
                        continue

                    # Keine Verzeichnis-Symlinks verfolgen.
                    if candidate.is_symlink() or getattr(candidate.lstat(), "st_file_attributes", 0) & 0x400:
                        continue

                    filtered_dirs.append(dirname)

                dirs[:] = filtered_dirs

                for filename in files:
                    if _installer_private(filename):
                        continue
                    checkpoint()
                    source_file = root_path / filename

                    # Keine Datei-Symlinks oder externen Ziele archivieren.
                    if source_file.is_symlink() or getattr(source_file.lstat(), "st_file_attributes", 0) & 0x400:
                        continue

                    if not is_inside(source_file, project_dir):
                        continue

                    # Zusätzliche Schutzprüfung, bevor die Datei gelesen wird.
                    if is_protected(source_file, for_backup=True):
                        continue

                    relative_path = source_file.relative_to(project_dir)

                    backup_archive.write(
                        source_file,
                        arcname=relative_path.as_posix(),
                    )

        # Integrität des ZIP-Archivs prüfen.
        with zipfile.ZipFile(backup_temp_zip, "r") as backup_archive:
            bad_file = backup_archive.testzip()

            if bad_file is not None:
                raise RuntimeError(
                    _update_text(text, language, "backup_validation_failed", bad_file=bad_file)
                )

            backup_contents = set(backup_archive.namelist())

            if config_file in configs and "config.json" not in backup_contents:
                raise RuntimeError(
                    _update_text(text, language, "backup_config_missing")
                )

            github_config_file = project_dir / "github_upload_config.json"
            if (
                github_config_file.is_file()
                and "github_upload_config.json" not in backup_contents
            ):
                raise RuntimeError(
                    _update_text(text, language, "backup_github_config_missing")
                )

        check_installed_version()

        # Das geprüfte Archiv erst nach erfolgreicher Installation aktivieren.
        checkpoint()
        if configs != read_configs():
            raise RuntimeError(_update_text(text, language, "config_error_title"))
        backup_dir = Path(tempfile.mkdtemp(prefix="oscam_backup_"))

    except Exception as backup_error:
        if backup_temp_zip is not None:
            try:
                backup_temp_zip.unlink(missing_ok=True)
            except OSError:
                pass

        report_failure(
            _update_text(text, language, "backup_error_title"),
            _update_text(text, language, "backup_error_detail", backup_error=backup_error),
        )
        return False

    # --------------------------------------------------
    # 6. Temporäres Rollback-Backup
    # --------------------------------------------------
    backup_files = []
    new_files = []
    deleted_files = []
    rollback_errors = []
    update_committed = False

    try:
        with zipfile.ZipFile(BytesIO(update_archive), "r") as archive:
            members = archive.namelist()

            file_members = [
                member for member in members
                if member != DELETION_MEMBER and not member.endswith("/")
            ]

            if not file_members:
                raise RuntimeError(_update_text(text, language, "archive_empty"))

            # GitHub-Archive müssen genau einen gemeinsamen Stammordner haben.
            first_parts = PurePosixPath(
                file_members[0].replace("\\", "/")
            ).parts

            if not first_parts:
                raise RuntimeError(_update_text(text, language, "archive_invalid_structure"))

            root_name = first_parts[0]
            updates = []

            for member in file_members:
                normalized_member = member.replace("\\", "/")
                member_path = PurePosixPath(normalized_member)
                parts = member_path.parts

                if (
                    not parts
                    or parts[0] != root_name
                    or member_path.is_absolute()
                    or ".." in parts
                    or any(":" in part for part in parts)
                ):
                    raise RuntimeError(
                        _update_text(text, language, "archive_unsafe_path", member=member)
                    )

                relative_parts = parts[1:]

                if not relative_parts:
                    continue

                relative_name = PurePosixPath(*relative_parts)

                if any(part in ("", ".", "..") for part in relative_parts):
                    raise RuntimeError(
                        _update_text(text, language, "archive_invalid_path", member=member)
                    )

                if any(
                    (part.casefold().rstrip(" .") in {
                        "speedy_oscam_build",
                        "speedy_bootstrap",
                    } or part.casefold().rstrip(' .').startswith('.speedy-provision-'))
                    for part in relative_parts
                ):
                    continue

                if any(_installer_private(part) for part in relative_parts):
                    continue
                # Refuse aliases before resolving them, including Windows junctions.
                target = project_dir.joinpath(*relative_parts)
                if is_protected(target, verified_version=relative_name.as_posix() == "version.txt"):
                    continue
                cursor = project_dir
                for part in relative_parts:
                    cursor /= part
                    try:
                        info = cursor.lstat()
                    except FileNotFoundError:
                        break
                    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                        raise RuntimeError(_update_text(text, language, "archive_unsafe_path", member=member))
                target = target.resolve()

                if not is_inside(target, project_dir):
                    raise RuntimeError(
                        _update_text(text, language, "archive_outside_project", target=target)
                    )

                # Geschützte Verzeichnisse und Dateien nie aktualisieren.
                if is_protected(
                    target, verified_version=relative_name.as_posix() == "version.txt"
                ):
                    continue

                if target.exists() and not target.is_file():
                    raise RuntimeError(
                        _update_text(text, language, "archive_target_not_file", target=target)
                    )

                updates.append((member, target))

            if not {project_dir / name for name in expected_markers}.issubset(
                    {target for _, target in updates}):
                raise RuntimeError(_update_text(text, language, "archive_invalid_structure"))
            if not updates:
                raise RuntimeError(
                    _update_text(text, language, "archive_no_project_files")
                )

            update_progress(
                23,
                _update_text(text, language, "progress_files_found", count=len(updates)),
            )

            # --------------------------------------------------
            # 9. Vorhandene Dateien für Rollback sichern
            # --------------------------------------------------
            update_progress(25, _update_text(text, language, "progress_backup_start"))

            for _, target in updates:
                checkpoint()
                if target.is_file():
                    backup_file = backup_dir / target.relative_to(project_dir)
                    backup_file.parent.mkdir(parents=True, exist_ok=True)

                    shutil.copy2(target, backup_file)
                    backup_files.append((target, backup_file))
                else:
                    new_files.append(target)

            deletion_backups = []
            for name, digest, target in pending_deletions:
                checkpoint()
                if matching_deletion(project_dir, name, digest, is_protected) is None:
                    continue
                backup_file = backup_dir / target.relative_to(project_dir)
                backup_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup_file)
                deletion_backups.append((name, digest, target, backup_file))

            update_progress(35, _update_text(text, language, "progress_backup_done"))

            # --------------------------------------------------
            # 10. Update installieren
            # --------------------------------------------------
            update_progress(40, _update_text(text, language, "progress_replace"))

            for index, (member, target) in enumerate(updates):
                checkpoint()
                if not configs and read_configs():
                    raise RuntimeError(_update_text(text, language, "config_error_title"))
                relative_target = target.relative_to(project_dir)

                # Vorhandene WAV-Dateien im sounds-Ordner erhalten.
                if (
                    target.is_file()
                    and target.suffix.lower() == ".wav"
                    and "sounds" in relative_target.parts
                ):
                    continue

                target.parent.mkdir(parents=True, exist_ok=True)

                temp_fd, temp_name = tempfile.mkstemp(
                    prefix=".oscam-update-",
                    suffix=".tmp",
                    dir=target.parent,
                )
                temp_target = Path(temp_name)

                try:
                    with os.fdopen(temp_fd, "wb") as destination:
                        with archive.open(member, "r") as source:
                            shutil.copyfileobj(source, destination)
                        if os.name == "posix" and target.suffix == ".sh":
                            entry = archive.getinfo(member)
                            mode = entry.external_attr >> 16
                            if entry.create_system == 3 and mode & stat.S_IXUSR:
                                os.fchmod(destination.fileno(), 0o755)

                    replace_error = None

                    for attempt in range(4):
                        try:
                            os.replace(temp_target, target)
                            replace_error = None
                            break

                        except PermissionError as exc:
                            replace_error = exc

                            if report_log is not None:
                                report_log(f"{attempt + 1}/4 · {os.path.basename(target)} · {type(exc).__name__}", "warning")

                            if attempt < 3:
                                time.sleep(0.5 * (attempt + 1))

                    if replace_error is not None:
                        raise replace_error

                finally:
                    try:
                        if temp_target.exists():
                            temp_target.unlink()
                    except OSError:
                        pass

                if not target.is_file():
                    raise RuntimeError(
                        _update_text(text, language, "install_file_failed", target=target)
                    )

                progress = 40 + int(
                    50 * (index + 1) / len(updates)
                )

                update_progress(
                    progress,
                    _update_text(text, language, "progress_install_file", current=index + 1, total=len(updates)),
                )

            for name, digest, target, backup_file in deletion_backups:
                checkpoint()
                if not configs and read_configs():
                    raise RuntimeError(_update_text(text, language, "config_error_title"))
                if matching_deletion(project_dir, name, digest, is_protected) is not None:
                    target.unlink()
                    deleted_files.append((target, backup_file))

            checkpoint()
            for name, expected in expected_markers.items():
                target = project_dir / name
                if read_regular_file_nofollow(target) != expected:
                    raise RuntimeError(_update_text(text, language, "install_file_failed", target=target))
            if configs != read_configs():
                raise RuntimeError(_update_text(text, language, "config_error_title"))
            # Until this atomic switch, even a failed install leaves backup.zip intact.
            _retain_previous_backup(persistent_backup_zip)
            os.replace(backup_temp_zip, persistent_backup_zip)
            update_committed = True

        shutil.rmtree(backup_dir, ignore_errors=True)
        update_progress(100, _update_text(text, language, "update_success_title"))
        return True

    except Exception as error:
        if update_committed:
            shutil.rmtree(backup_dir, ignore_errors=True)
            if report_log is not None:
                try:
                    report_log(type(error).__name__, "warning")
                except Exception:
                    pass  # The transaction is already committed.
            return True

        # --------------------------------------------------
        # 12. Fehler: Rollback versuchen
        # --------------------------------------------------
        timestamp = time.strftime("%H:%M:%S")

        if report_log is not None:
            report_log(
                _update_text(text, language, "update_failed_log", timestamp=timestamp, error=error),
                "error",
            )
            report_log(
                _update_text(text, language, "rollback_start", timestamp=timestamp),
                "warning",
            )

        # Neu angelegte Dateien entfernen.
        for target in reversed(new_files):
            try:
                if target.exists() and target.is_file():
                    target.unlink()
            except Exception as rollback_error:
                rollback_errors.append(
                    f"{target}: {rollback_error}"
                )

        # Vorhandene Dateien wiederherstellen.
        for target, backup_file in reversed(backup_files + deleted_files):
            try:
                if backup_file.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(backup_file, target)
            except Exception as rollback_error:
                rollback_errors.append(
                    f"{target}: {rollback_error}"
                )

        details = _update_text(text, language, "update_failed_detail", error=error)

        if rollback_errors:
            details += (
                _update_text(text, language, "rollback_incomplete_detail", backup_dir=backup_dir)
                + "\n".join(rollback_errors)
            )

            if report_log is not None:
                report_log(
                    _update_text(text, language, "rollback_incomplete_log", timestamp=timestamp, backup_dir=backup_dir),
                    "error",
                )
        else:
            details += (
                _update_text(text, language, "rollback_restored")
            )

            shutil.rmtree(backup_dir, ignore_errors=True)
            try:
                backup_temp_zip.unlink(missing_ok=True)
            except OSError:
                pass  # The verified pre-update archive is still usable.

            if report_log is not None:
                report_log(
                    _update_text(text, language, "rollback_completed", timestamp=timestamp),
                    "success",
                )

        report_failure(
            _update_text(text, language, "update_error_title"),
            details,
        )

        return False
