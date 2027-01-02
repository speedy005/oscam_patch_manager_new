# OSCam Patch-Manager 3.4.5

- Main menu buttons use single-line labels and consistent heights and font sizes at each scale. Music only starts automatically when explicitly enabled. Older sessions no longer overwrite the playback preference on exit. Thanks to Kurtaran for reporting the issue.
- GitHub Public Mode shows OSCam and both published EMU patch revisions separately. Check status distinguishes workflow failures from pending security approvals.
- At Kurtaran’s suggestion, the player saves the track, position, volume and on/off state. When enabled, it resumes at the saved position after a restart or update. “Disable all application sound effects” mutes effects independently of music.
- The online patch picker also offers MOHAMED19OS/oscam-emu-patch as an external source. It shows origin, revision, EMU and SHA-256. Manual save only, with no automatic application or approval by speedy005.

---

# OSCam Patch-Manager 3.4.4

- Select individual toolchains in the multi-architecture builder and reuse verified downloads. Action colours preserve button heights. When speedy OSCam Git lags behind, the status flashes orange and shows both revisions. Once the sources match, the green status flashes in sync with the build prompt. Streamboard and GitHub are shown separately. Thanks to Kurtaran for the suggestion.
- GitHub Control Center provides private revision checks and confirmed workflow runs. The system console displays steps, links and available job logs. The separate Patch Automation button has been removed.

---

# OSCam Patch-Manager 3.4.3

- Check OSCam settings and readers by line, run read-only CAM diagnostics and review each receiver and active slot in Multi-Box Sync. Auto-Diff previews local Git changes before saving a new patch. Thanks to Del Piero for the ideas in version 1.8.

---

# OSCam Patch-Manager 3.4.2

- Main menu buttons match the height of Create patch. Text, icons and spacing scale from 50% to 200%. The live console heading sits slightly higher.

---

# OSCam Patch-Manager 3.4.1

- Cancel closes the splash screen, stops its audio immediately and opens the main window exactly once, including after an update.
- Patch and tool buttons fill each row. Spacing and heights adapt to the selected scale, icons and translated captions.

---

# OSCam Patch-Manager 3.4.0

- The application folder stores the CAM, startup script and encrypted settings for each receiver and verified slot. Replacement preserves the previous service state. If recovery is uncertain, the journal remains available.
- S3, S4 and NCam use oscam-emu.patch for EMU 802 and 803. The previous patch is kept as a dated .bak file.
- Splash audio stops on cancellation and normal completion.

---

# OSCam Patch-Manager 3.3.9

- When upgrading from 3.3.8, run the verified 3.3.9 updater separately. The old update button can fail on installer backups and overwrite the existing backup.zip.
- With Delpiero: saved receiver, multiboot and CAM overview, anonymous diagnostics, backup history, storage and local WebIF CSS designer.
- Turning music off stops playback immediately. The player and main window keep the same track selected.
- Update backups leave installer history untouched and preserve the previous backup ZIP.

---

# OSCam Patch-Manager 3.3.8

- Restarts preserve launch arguments more reliably. Switching profiles restores the tab and port. A locked keyring no longer triggers a lookup of legacy credentials. CAM restore checks service status before and after the backup.
- Window placement adapts to DPI changes. CFG comparison handles additional file headers. Upload confirmation checks the target and commit.
- OSCam and patch revisions are shown separately for EMU 802 and 803. If they differ, you can confirm the verified base of the published patch.

---

# OSCam Patch-Manager 3.3.7

- Cancel on the splash screen stops startup without opening the main window.
- CAM rollout now includes file comparison, backup and restore. Git Sync reports the verified mirror revision and EMU workflow status. Audio playback and update windows have been revised.
- Thanks to Delpiero for the CAM rollout prototype and the ideas for numbered steps, a local workspace and an integrated startup script editor.

# OSCam Patch-Manager 3.3.6

- More compact update windows with a capped initial size and highlighted heading.
- The builder remembers its window size. Before installation or a build it can create a missing workspace after confirmation. An empty field suggests OSCam-Builder in your home folder.
- The CAM window shows expected and received SSH fingerprints in a scrollable status area. A mismatch still blocks the connection.
- Audio output is checked again after startup. Window close and update restart allow time for the exit sound.
- Thanks to Kurtaran’s feedback, the multi-architecture builder is now the first button in Custom Build Tools.
- Receiver Center supports separate multiboot profiles. Add a multiboot image for independent WebIf and CAM settings, ports, services and paths. SSH and SFTP require the SHA256 fingerprint verified on the receiver for each image and port. Save, load or delete each login in the system keyring. FTP is unencrypted.
- Select the active image manually. Image host keys and saved logins require an unlocked system keyring. Linux supports Secret Service. Switching connections clears password fields.
- The base profile now offers a comparison dialog for changed SSH and SFTP fingerprints. No key is accepted automatically.
- The EMU 802/803 upload button is hidden. Internal functions and interfaces remain available.
- CAM discovery detects systemd, init.d and running OSCam and NCam processes even with dynamic paths. Custom script folders and manual selection remain available. SFTP scans handle timeouts. Status checks read the actual executable path.
- The CAM window is more compact. A Windows listening test from 3.3.5 to 3.3.6 confirmed clicks and sound effects after automatic restart and the exit sound on closing.
- For recognized native services, CAM control checks process identity and PID files, warns about killall and verifies recovery. Other processes with the same name may be affected. A different directory owner can be trusted once or by revocable consent per profile and service. The owner could replace the program after verification.
- CAM management lists detected programs and their process status. Select script, executable and configuration paths via SFTP and save them per image. Ambiguous configurations require a choice. Unsafe scripts cannot control services.
- On exit and update restart the player saves its position and releases the music file and audio output. Volume is preserved.
- Following Kurtaran’s feedback, the multi-architecture builder warns about duplicate CFG/EMU patches and conflicting static library options. It makes no automatic changes. On Windows, access time changes alone no longer prevent cleanup of old patch backups.

---

# OSCam Patch-Manager 3.3.5

- Updated version display, progress and installation log in the update windows.
- System Center and Receiver Center have new icons, flexible dialogs and names in eight languages.
- Builder columns adapt to the window. Open the guide with the help button or F1.
- Clicks and other effects recheck the audio output at startup and on device changes to handle short delays after updates.
- The splash screen uses chord.wav as a fallback for automatic Impact selection.

---

# OSCam Patch-Manager 3.3.4

- Thanks to Kurtaran for reporting window sizing issues. Update confirmation and installation logs now adapt to the available screen space when opened or moved between monitors. Both windows remain resizable.
- Open the independently developed multi-architecture builder in System Tools → Custom Build Tools. Thanks to Delpiero for the inspiration, now acknowledged in the builder credits.
- The builder remembers workspace, source and toolchain folders, checks compilers and detects OSCam and EMU versions in the selected sources. The existing EMU repository shortcut remains available. The builder does not apply patches automatically.
- Build ARM, Mipsel and SH4 statically or dynamically, individually or in a batch of six. GigaBlue is a separate dynamic profile. Linux and Windows with WSL support live logs, progress, cancellation, binary checks and ZIP export.
- SDKs are downloaded separately after confirmation and verified with SHA-256. The builder warns about outdated OpenSSL versions. Use only trusted sources and tools.
- The interface supports eight languages and 85 themes. Builder buttons, tooltips and messages are localized. External tools retain their original output.
- SSH and SFTP stop before login if the host key confirmed for the session conflicts with the stored key.

---

# OSCam Patch-Manager 3.3.3

Custom Build Tools: select a working directory, copy files and confirm trusted scripts with live output. Three CAM tabs, larger editor, file selection and connection diagnostics. Compare unknown SSH fingerprints independently before accepting for this session. Installation messages stay in the update window. Prevent overlapping patch buttons when switching themes or languages.

---

# OSCam Patch-Manager 3.3.2

Larger resizable system tools and config editor, themed CAM controls and login tests for FTP, FTPS, SFTP and SSH. Auto Backup now uses timestamped folders under Auto-Backup in the application directory, without recursion. Open the folder directly. Fixed visible console markup. Independent SSH password test with strict host key checks. Discover systemd units and init.d scripts, save a selected service or an absolute script path in the profile and verify the actual process state. Select existing config files. Closing offers Save, Discard or Cancel. Automatic backup and write verification without restarting the CAM. System tools → Open Emu patch folder (portable/output/). Updated the wording of add-on integration and folder upload restrictions.

---

# OSCam Patch-Manager 3.3.1

Receiver profiles, FTP/FTPS/SFTP config editor with encrypted backups and rollback, SSH control of a single CAM via systemd or init.d. System tools include Style Mix, Auto Backup and System Cleaner with quarantine.

---

# OSCam Patch-Manager 3.3.0

Separate EMU files with destination checks and backups before replacement. oscam-emu-802.patch / oscam-emu-803.patch

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

Version 3.3.0 includes the features of development build 3.2.10. Turkish labels for the update button and interface scaling have been corrected. The update applies to 3.2.9.

---

# OSCam Patch-Manager 3.2.10

Renew patch offers all four local methods for EMU 802 and 803. Classic 803 now selects the matching repository when an 802 preset is active. Pinned revisions and custom branches are never transferred between sources. Version checks remain active.

---

# OSCam Patch-Manager 3.2.9

Classic creation and GitHub comparison each offer EMU 802 and 803. The target version is checked before export. The larger update window displays progress, percentage and a live log. After successful installation you can accept or decline a restart.

The new controls, progress messages, version errors and installation log are available in all eight languages.

The update progress bar uses a contrasting theme color. Startup update errors now show the actual cause once.

---

# OSCam Patch-Manager 3.2.8

Log privacy and live status now have separate copy actions. Switching tabs or checking the receiver preserves the log counts. Raw log selections cannot be copied or cut. Receiver tools remember window geometry. On Windows, profile backups go to Receiver-Sicherungen in the project directory on D:.

---

# OSCam Patch-Manager 3.2.7

Receiver tools now appears immediately before Choose patch. Fetch and copy anonymized status retrieves OSCam counts without copying names, addresses or channels. HTTPS supports Digest and challenged Basic authentication. TLS, HTTP 401 and HTTP 403 have distinct messages. Saving a profile keeps the current login in memory. Local HTTP login and 30-second polling require explicit confirmation for the selected receiver. Prefer HTTPS.

The live check accepts OSCam status XML with a trailing CDATA log. The log is discarded. The diagnostic line shows the API path, HTTP code, media type and processing step. XML-OK means the status was parsed. Only anonymous counts can be copied. HTTP is unencrypted even with Digest. Use it only on a trusted LAN.

# OSCam Patch-Manager 3.2.6

English

Special thanks to Delpiero for his ideas and the new features he contributed through his mod!

- Manage receiver profiles, open WebIf in your browser and check live client and reader counts. You can save credentials in the system vault.
- The log preview shows only event types and counts. Profiles are backed up before changes. The cleaner quarantines old temporary files.
- Generate a local oscam.conf and open the build folder directly.
- See the day of the week, try Style Mix, four Delpiero themes and Speedy005 Neon Green. Preview and save a custom banner or restore the original.

Español

¡Muchas gracias a Delpiero por sus ideas y las nuevas funciones que aportó con su versión modificada!

- Gestiona perfiles de receptores, abre WebIf en el navegador y consulta en directo el número de clientes y lectores. Puedes guardar las credenciales en el almacén seguro del sistema.
- La vista previa del registro solo muestra los tipos de eventos y su frecuencia. Se crea una copia de los perfiles antes de modificarlos. La herramienta de limpieza pone en cuarentena los archivos temporales antiguos.
- Genera un archivo oscam.conf local y abre directamente la carpeta de compilación.
- Consulta el día de la semana y prueba Style Mix, los cuatro temas de Delpiero y Speedy005 Neon Green. Puedes previsualizar y guardar un banner personalizado o restaurar el original.

Português

Muito obrigado ao Delpiero pelas suas ideias e pelas novas funcionalidades que introduziu na sua versão modificada!

- Faça a gestão dos perfis dos recetores, abra o WebIf no navegador e consulte em tempo real o número de clientes e leitores. Pode guardar as credenciais no cofre do sistema.
- A pré-visualização do registo mostra apenas os tipos de eventos e a sua frequência. Antes de cada alteração é criada uma cópia de segurança dos perfis. A ferramenta de limpeza coloca os ficheiros temporários antigos em quarentena.
- Gere um ficheiro oscam.conf local e abra diretamente a pasta de compilação.
- Consulte o dia da semana e experimente o Style Mix, os quatro temas do Delpiero e o Speedy005 Neon Green. Pode pré-visualizar e guardar uma faixa personalizada ou repor a original.


---

# OSCam Patch-Manager 3.2.5

- Only the latest automatic patch backup is retained after verification. The program checks SHA-256 and reads back the new patch before removing older automatic backups. The InfoScreen shows the paths, cleanup results and ZIP checks.

# OSCam Patch-Manager 3.2.4

- The installer checks the exact source commit and tree for this release. The signed installer ZIP includes the verified source files. Python dependencies still use hash-locked packages.
- Fixed the private state directory permissions for new Linux installations. New installations are tested on Linux and Windows before signing.

# OSCam Patch-Manager 3.2.3

- The InfoScreen centers the greeting, copyright, header, statistics and progress independently of the previous log entry. System information retains its original formatting and ordinary logs remain left-aligned.

# OSCam Patch-Manager 3.2.2

- The resizable update dialog opens centered at 800 × 600 logical pixels when space permits. The changelog scrolls independently so the action buttons stay visible.
- Long labels and buttons fit better in the build log history, Patch Doctor, music player and startup settings.

# OSCam Patch-Manager 3.2.1

- The InfoScreen also shows progress, warnings and dialog results. Checks preserve the session history. Scroll up to read previous messages and return to the bottom to follow new entries. Recognized credentials are masked. Text follows the interface scale.
- The main window starts maximized. Choose Restore to resize it freely. F11 switches between full screen and the previous window state.

# OSCam Patch-Manager 3.2.0

## 3.2.0 – Resizable windows and high-DPI layouts

- Resize the main window, patch comparison, music player and dialogs. Scroll bars keep controls accessible on smaller desktops and at higher display scales.
- Restore window size and position for the main window, patch comparison and music player. The main window also remembers maximization. Press F11 to toggle full screen.
- Keep the existing interface scale and adjust windows to the available desktop when the screen changes.

---

# OSCam Patch-Manager 3.1.9

## 3.1.9 – Startup console and revision blinking

- The copyright line stays centred even after a [MUSIC] message.
- Changing the interface scale no longer interrupts the three synchronized flashes. The revision still flashes if the banner is hidden. For a confirmed current revision, the number stays red and the status stays bold and green.

---

# OSCam Patch-Manager 3.1.8

## 3.1.8 – Console text and scrolling

- Plain text, HTML and rich text in the live console follow the same interface scale. Colours, bold text and symbols are preserved.
- The “What are we building today?” banner scrolls with the progress bar and can be hidden in the scaling dialog. Revision blinking continues when the banner is hidden.

---

# OSCam Patch-Manager 3.1.7

## 3.1.7 – EMU repository review, patch sounds and scaling

- Select a saved repository and view its target branch for EMU 802/803. Check GitHub repository permissions and branch protection on demand. Uploads remain blocked.
- Both patch methods avoid duplicate sounds and respect mute. Cancelling the dialog and finding no differences have distinct cues. The original WAV files are unchanged.
- Scaling from 50% to 200% now covers existing and new rich text in the console, revision labels and adaptive dialogs. Small screens use more legible button text and consistent row heights and spacing.

---

# OSCam Patch-Manager 3.1.6

## 3.1.6 – Small screens, repository monitoring and sound feedback

- The scale range is now 50–200%. Automatic scaling takes available screen space, logical DPI and wrapped rows into account. Small-screen dialogs and button widths adapt to translated labels. Saved scale settings are preserved.
- System monitoring checks speedy OSCam Emu New immediately after speedy OSCam Emu.
- Sound effects respect mute and volume settings. Patch and update actions report their results without redundant cues. The sound test is available in all six languages.
- Patch actions use the original WAV effects, including without a GUI. Muting blocks fallback playback. The automatic system check skips its extra start cue.

---

# OSCam Patch-Manager 3.1.5

## 3.1.5 – Patch methods and connection status

- A failed individual check no longer marks the entire network offline. Repository checks distinguish timeouts, missing Git, denied access and unconfirmed results.
- An empty author is shown as not set. Classic patches use the same unknown author marker as GitHub comparisons. Saved names are preserved.
- The log identifies each method. Both dialogs show variant availability. Patch status displays cached information only and creates no file.
- Classic patches compare the full selected commits. GitHub comparisons use two fixed master branches and exclude .github, .gitlab and emu.

---

# OSCam Patch-Manager 3.1.4

## 3.1.4 – Revision colours and file details

- After three synchronized flashes, the verified revision stays red and the status message stays green. The entire line is bold.
- File details are bold with distinct colours. File sizes appear in KiB with two decimal places.

---

# OSCam Patch-Manager 3.1.3

## 3.1.3 – Revision notifications and file details

- Background revision checks continue as before. The log shows the first result and subsequent status or revision changes only.
- After patch creation, download or ZIP creation, the console highlights the OSCam-Emu revision, exact file size in bytes, file name and full path.

---

# OSCam Patch-Manager 3.1.2

## 3.1.2 – Button layout and revision display

- Console buttons fill the available row width with consistent spacing. Folder and repository buttons share four aligned columns. Button widths account for translated labels and interface scaling.
- The verified OSCam revision appears green in the console and status display. It turns red three times in sync with “What are we building today?” and then stays green. The same timer controls all three displays.
- Patch copying to S3, S3-Speedy, NCam Bonecrew and S4 uses portable paths and saved destinations. File selection, ZIP creation and project backups use the installation directory. Cleanup only removes the patch and ZIP outputs.
- Git revision changes check the checkout and local edits. Patch copying and archiving reject mismatched selected commits.

---

# OSCam Patch-Manager 3.1.1

## 3.1.1 – Update restart, portable paths and revision display

- The replacement GUI waits for the previous process to exit and uses the normal launch sequence for full screen, saved scaling, fonts and button sizes.
- Managed checkouts, generated files and patch backups now use `portable/workspaces`, `portable/output` and `portable/backups` under the program directory. Relative settings are resolved there from the program root. Existing data and credentials stay in place.
- One timer synchronizes three flashes of the revision and “What are we building today?”. Only a verified match returns to green after each red flash. A mirror-only result stays amber between flashes.

---

# OSCam Patch-Manager 3.1.0

## 3.1.0 – OSCam revision status and patch file location

- Show a green current revision when Streamboard and speedy OSCam Git report the same verified commit. Keep local checkout details separate.
- If Streamboard is unavailable, show the verified online revision from speedy OSCam Git and mark the comparison as unavailable. Report a synchronization mismatch only for two different verified commits.
- Keep the revision and “What are we building today?” blinking together three times in all six languages.
- Both creation methods now save `oscam-emu.patch` in the application data directory. Before replacing a different file, the application saves and verifies a backup alongside it. The patch header, revision information and validation checks are unchanged.
- Clarify the buttons and descriptions in the Create patch and Renew patch dialogs in all six languages. Buttons adapt to the selected font and label length.

---

# OSCam Patch-Manager 3.0.9

## 3.0.9 – Faster startup and removal of legacy build tools

- Reduce the default minimum splash screen duration from 22 seconds to 2 seconds. Saved preferences and all required startup checks are preserved.
- Remove SpeedyNitro and the separate Speedy OSCam Build Tool. S3, S4 and NCam remain available.
- Clean up obsolete program files only when their SHA-256 checksums match the originals. Preserve user files, modified files and symbolic links. Log the removal of the two protected legacy files on startup.
- Fix startup after moving an installation on Windows. Completed migration records can refer to an earlier application folder. Recovery still requires the original paths.
- Restore classic patch creation when the managed checkout is missing or empty. Preserve older checkouts and local changes, and validate selected revisions against their source.
- Select the EMU repository in the creation and renewal dialogs. The new speedy005/oscam-emu-new option is available alongside the existing sources. The selection is stored locally. The GitHub-compatible comparison keeps its fixed endpoints.
- Add regression tests for cleanup, migration, Git workspaces and repository selection.

---

# OSCam Patch-Manager 3.0.8

## 3.0.8 – Exit dialog and scaling controls

- Do not start a moving task indicator simply by opening the exit confirmation. The existing final closing animation remains available only after confirmation and the background-task guard.
- Give the scaling slider a larger, high-contrast handle, stable dialog sizing, 1% keyboard steps and 5% page steps. Update the percentage during dragging and apply the preview on release.
- Give Reset its own full-width row; preserve Save, Cancel and the existing scaling range.

---

# OSCam Patch-Manager 3.0.7

## 3.0.7 – Patch panel layout polish

- Increase the vertical spacing between the PATCH & BUILD title and the first row of buttons.
- Preserve the existing button order, responsive layout and functionality.

---

# OSCam Patch-Manager 3.0.6

## 3.0.6 – Styled audio status lines

- Place the actual first Qt Multimedia revision and click reports immediately below the successful system-check footer, even when they arrive later.
- Center both lines at 14 pt, with a cyan revision label, amber click label and green audio backend text.
- Preserve playback, revision synchronization and the remaining audio diagnostics. Failed or cancelled checks do not generate fake success information.
- After confirmed exit and completion of background activities, show a left-to-right rainbow closing sweep for 1.1 seconds, even with sounds disabled. This is a visual animation, not measured task progress.

---

# OSCam Patch-Manager 3.0.5

## 3.0.5 – Responsive console toolbar

- Show all nine console toolbar buttons on one row whenever they fit.
- Keep OSCam Control Center, Compare Patches, Achievements and Help together in that order. On narrow windows, the entire four-button group wraps together.
- Account for the full toolbar's natural width when choosing the initial window size.
- Preserve all button captions, connections, styles and existing functions.

---

# OSCam Patch-Manager 3.0.4

## 3.0.4 – Qt progress bar hotfix

- Fix the QPainter scope error triggered by the Program Folder button and other activity displays.
- Use the existing module-level QPainter import and import QLinearGradient alongside it.
- Preserve busy, settled, error and native progress rendering, with four regression tests covering the paint paths.
- Keep the startup console and audio refinements from 3.0.3 unchanged.

---

# OSCam Patch-Manager 3.0.3

## 3.0.3 – Cleaner startup console

- Explicitly center the copyright notice and the system-check completion message using Qt-compatible paragraph alignment.
- Hide the four routine Qt Multimedia log messages for info, login, start and success.
- Keep audio playback, volume settings, fallback diagnostics and the revision sound unchanged.
- No changes to the existing system-check operations.

---

# OSCam Patch-Manager 3.0.2

## 3.0.2 – Readable module windows and grouped help button

- Compare Patches, Achievements and Help now stay together on the same toolbar row, with the six preceding tools grouped above them.
- All ten Control Center module windows use scrollable, screen-fitting content.
- Module fonts inherit the Control Center default (16 pt out of the box); A− and A+ allow 12–24 pt, and Default restores 16 pt.
- Each module stores its own text size. Enlarged text includes labels, buttons, input controls, tables, headers and plain text/log views. Legacy font-size declarations are adjusted without changing colors; graphical status lamps are preserved.
- All six languages and the offline Help Center are updated.
- No changes to existing module functions, task handlers, build operations, revision validation, or startup optimizations.
- 172 automated tests passed (6 new tests since 3.0.1). Native Qt rendering, long translated labels, zoom and table layout require practical verification on the target system.

---

# OSCam Patch-Manager 3.0.1

## 3.0.1 – Control Center readability, cleaner toolbar and faster startup status

- Increased the Control Center's overview, module cards, descriptions, labels, buttons and tooltip font to at least 16 pt by default.
- A− / A+ controls (12–24 pt) and Default reset, localized in six languages.
- Restore saved normal window size, maximized state and text size. Preserve the existing window-size preference and fit smaller monitors.
- Adaptive module card columns and scrollable content.
- Removed the AI Assistant button, launcher, translations and Help Center references. The legacy unused module file is retained because this is an additive change package.
- Achievements now sits directly after Compare Patches in the main toolbar; Help remains available.
- Start the system check and revision check on the first event-loop turn after GUI initialization instead of after 2 seconds and 1.5 seconds.
- Allow the provisional GitHub mirror preview after one second instead of five. Full source confirmation remains separate and unchanged.
- Run the five existing reachability checks concurrently, with the original endpoints, timeouts, display order and result semantics. Progress advances on completed checks.
- Trigger the existing synchronized animation as soon as the confirmed revision and system check are ready, without waiting to launch the separate app-version check.
- No changes to task handlers, separate module windows, revision validation, Git operations or patch functionality. Slow network responses can still delay final confirmation; actual startup speed requires testing on the target system.
- Native GUI rendering requires a practical test on Windows/WSL/Linux; PyQt6 is not installed in the test environment.

166 automated tests passed (12 new tests since 3.0.0).

---

# OSCam Patch-Manager 3.0.0

## 3.0.0 – Help Center readability and window preferences

- Increased the default help article font to 16 pt and enlarged topic/navigation text.
- A− / A+ controls for help text from 12 to 24 pt; Default restores 16 pt. Controls are localized in all six languages.
- Restore saved help window dimensions, maximized state and text size when reopened, including after application restart.
- Help-specific QSettings keys; the main window and all existing task settings are unchanged.
- Limit window size to the available display and keep it reachable on smaller monitors. Do not retain potentially off-screen coordinates.
- Preserve the offline help content, search and read-only behavior.

Practical Qt rendering and native Windows/WSL/Linux window-manager behavior still require verification. Settings are saved when the help dialog closes normally.

154 automated tests passed (10 new preference and layout-constraint tests).

---

# OSCam Patch-Manager 2.9.9

## 2.9.9 – Help Center Update

- New Help button in the live console toolbar, grouped with Achievements and AI Assistant.
- Fully offline help: twelve curated topics in German, English, Greek, Italian, Polish and Turkish (72 localized articles).
- Automatic language selection from the running application, localized navigation, accent-insensitive topic and full-text search, and a scrollable reading view.
- Explain general application functions, logs, diagnostics, revision and progress status, paths, backups, sounds, appearance, updates and troubleshooting.
- Clearly document existing availability restrictions and distinguish status information from execution.
- Adapt the dialog to available screen size and the active theme; display the actual running application version.
- Read-only help: no external content, network calls, command execution or operational changes.
- Existing sound and progress improvements remain unchanged.

Live GUI rendering, scaling and translations still need practical verification on Windows/WSL and Linux. The help covers categories of existing functionality, not every individual operation or external tool.

144 automated tests passed (7 new help-content and wiring tests).

---

# OSCam Patch-Manager 2.9.8

## 2.9.8 – System sound update

- Register one shared system sound manager for the existing GUI and worker sound calls.
- Dispatch requests from background threads to the GUI thread.
- Preserve the existing PCM UI sound patterns and click-volume boost.
- Handle loading delays and unavailable Qt audio devices with a Windows WAV fallback or available local Linux players (paplay, pw-play, aplay). No extra installations, elevation, or shell calls.
- Click the TON/SOUND status label for a manual sound test and session-only volume/mute controls.
- Preserve 2.9.7 progress reporting and existing task-completion signals. No synthetic success sounds after a generic button click.
- The separate music player, startup splash audio and task logic are unchanged.

Audio fallback is best-effort; unavailable Windows/WSL audio devices may still prevent playback. Live audio output must be verified by a listener with Windows 11 / WSLg. Legacy external sound paths outside the central manager are not all replaced.

137 automatisierte Tests bestanden (7 neue Sound-Routing-Tests).

---

# OSCam Patch-Manager 2.9.7

## New in 2.9.7 – Progress display update

- Hide the startup completion banner when a wrapped action is clicked, so it cannot cover its activity indicator.
- Show a readable, animated task caption while progress is unknown, without claiming an arbitrary percentage.
- Let actual progress values and explicit status messages replace the activity indicator.
- Remove automatic 15% and 100% values and success sounds from the generic action wrappers. Callback return values are not proof that background work finished.
- Preserve the startup revision check and synchronized blinking on successful startup.
- Report system-check errors rather than an unconditional 100% completion.
- Existing operation-specific behavior, permissions, repository settings and patch restrictions are unchanged.

The actual Windows/PyQt6 rendering and individual long-running tasks still need a practical GUI test. Synchronous actions that block the UI thread cannot animate while blocked; the initial caption is drawn before invoking the callback.

130 automated tests passed (including 6 new presentation tests).

---

# OSCam Patch-Manager 2.9.6

## New in 2.9.6

- Start background revision monitoring at 1.5 seconds instead of 4.5 seconds after startup.
- Check the fixed public GitHub mirror independently in parallel with the existing full two-source verification.
- After five seconds, if the full check is still pending and the mirror is verified, show an explicitly provisional yellow status. The mirror probe has a twelve-second time budget.
- Preserve the original full verification result, update eligibility, repository and patch operation logic. A mirror-only observation is never promoted to a full result.
- Synchronized three-cycle blinking still waits for the full verification and completed system check.

Live Windows timing and GUI behavior still need practical verification.

---

# OSCam Patch-Manager 2.9.5

## New in 2.9.5

- Remove the Speedy OSCam Build Tool button from the installation tools panel.
- Allow the remaining buttons to reflow without the former paired-button constraint.
- Preserve existing files, configuration, other actions, and all authorization and availability checks.

No installed standalone build tool files are deleted. Existing disabled actions remain disabled.

- The renewal button now opens a method-information dialog. The GitHub option displays the last observed revision status; the classic method remains disabled. No patch is regenerated by this dialog.

---

# OSCam Patch-Manager 2.9.4

## New in 2.9.4

- Clearly identify the conflict between the configured workspace and the application folder in the read-only path overview.
- Show both folder locations and provide separate navigation buttons for existing folders.
- Distinguish matching paths, distinct readable Git HEADs, and unreadable or missing local repositories.
- Preserve all existing configuration, files, repository contents and operation paths.

This is a diagnostics and navigation update, not a change to patch generation or the configured workspace.

---

# OSCam Patch-Manager 2.9.3

## New in 2.9.3

- Increase the local-checkout notice in the OSCam status log from 16 px to 26 px, bold orange, matching the revision status line in size.
- Preserve the original separate timestamp, revision and source colors, all folder navigation and repository checks. Presentation-only correction.

---

# OSCam Patch-Manager 2.9.2

## New in 2.9.2

- Replace the main working-folder shortcut with a Program Folder shortcut using the actual installed application location, not the shell's working directory.
- Retain existing working-directory navigation and settings in the context menu; provide direct read-only path diagnostics and program-relative folder navigation.
- Compare the program-folder Git HEAD with the last verified online HEAD, explicitly distinguishing equal, different and unverified commits. No inference about ancestry or working-tree status.
- Existing execution paths, managed data locations, repository operations and protected settings remain unchanged.

---

# OSCam Patch-Manager 2.9.1

## New in 2.9.1

- Restore the compact green revision indicator next to Settings.
- Restore three synchronized flashes of the revision number and welcome banner, using the original red revision accent and 300 ms timing.
- Restore the color-coded OSCam console message with timestamp, revision and source. Online-only verification remains explicitly identified; missing local checkout is reported separately.
- Stack the existing creation-method dialog buttons vertically to prevent clipped captions. Cancel is the default.
- Add a read-only path inventory rooted in the actual application directory, independent of the shell working directory. Distinguish files and folders next to the executable from the currently configured data paths; inspect the two local Git locations separately.
- Display-only changes; repository checks, creation methods, and upload behavior are unchanged.

---

# OSCam Patch-Manager 2.9.0

## New in 2.8.8

- Show the last verified online revision and local HEAD separately in the creation-method chooser.
- Add a read-only revision refresh button; distinguish pending, missing local checkout, current, newer online revision and failed verification.
- Existing revision selection and both creation methods remain unchanged. No automatic checkout, base selection or remote write.

---

# OSCam Patch-Manager 2.8.9

## New in 2.8.8

- Show the last verified online revision and local HEAD separately in the creation-method chooser.
- Add a read-only revision refresh button; distinguish pending, missing local checkout, current, newer online revision and failed verification.
- Existing revision selection and both creation methods remain unchanged. No automatic checkout, base selection or remote write.

---

# OSCam Patch-Manager 2.8.8

## New in 2.8.8

- Show the last verified online revision and local HEAD separately in the creation-method chooser.
- Add a read-only revision refresh button; distinguish pending, missing local checkout, current, newer online revision and failed verification.
- Existing revision selection and both creation methods remain unchanged. No automatic checkout, base selection or remote write.

---

# OSCam Patch-Manager 2.8.7

## New in 2.8.7

- Clarify the OSCam status message when the two online base refs agree but the local base checkout is absent.
- Show a neutral informational label with the verified remote revision and explicitly state that the local base is not checked out.
- Keep all Git verification, local state, error reporting for other conditions, upload and build safeguards unchanged.

---

# OSCam Patch-Manager 2.8.6

## New in 2.8.6

- Retain the EMU 802/803 upload button label and open a read-only selection dialog instead of starting the legacy dual-variant upload routine.
- Inspect the local committed HEAD and tree or view the previously recorded archive tag for each legacy variant. Archive references are not live verified.
- No upload, workflow dispatch, credential access, branch change or remote modification from this dialog. Existing GitHub Actions developer mode remains unchanged.

---

# OSCam Patch-Manager 2.8.5

## New in 2.8.5

- Fixed a location mismatch introduced in v2.8.4: the GitHub-compatible local output is now saved to the application's canonical user-data file, oscam-emu.patch, not the program directory.
- Existing file tools use the same path. Previous output is still backed up before replacement.
- Existing program-directory copies are left untouched. Explicit patch-folder cleanup still removes the active file.
- No changes to the comparison algorithm, metadata header, signing key or upload behavior.
- 68 automated offline tests passed; the corrected location still needs a Windows live check.

---

# OSCam Patch-Manager 2.8.4

## New in 2.8.4

- The GitHub-compatible local comparison now saves the verified result as **oscam-emu.patch** in the same program directory.
- If the output already exists and differs, the previous contents are backed up before atomic replacement. Identical contents are left untouched.
- The previous standard method, comparison logic, header format, security controls and signed update process remain unchanged.
- 67 automated offline tests passed. Windows testing of the new fixed filename is still required.

---

# OSCam Patch-Manager 2.8.3

## New in 2.8.3

- **Create patch:** choose the existing Git method or a new GitHub-compatible local source comparison.
- The new mode compares the public master branches of the configured upstream mirror and fork, using the same comparison scope as the supplied workflow.
- Retains the application's existing author, version and commit-date header generator, with truthful base/target and verified tree metadata.
- Local comparison only: no automatic upload, workflow execution or repository modification.
- Checks the comparison using an isolated temporary index. The generated filename is shown in the log; existing patch files are not overwritten. Use Select patch to choose the exported file for existing tools.
- Existing build, fork status, token storage and signed update mechanisms remain unchanged.
- 62 offline tests passed, including synthetic repository fixtures; the live Windows interface and online source comparison still need maintainer testing.

---

# OSCam Patch-Manager 2.8.2

## New in 2.8.2

- **Upstream status inside the Patch Manager:** see upstream-only and fork-only commit counts without opening a browser.
- **Clearer Developer mode:** wider dialog, three concise buttons and more room for workflow inputs.
- **Correct comparison direction:** your fork as base, upstream as head.
- Browser opens only after explicit confirmation for comparison or Sync Fork.
- Owner verification remains mandatory; public status requests do not transmit the Actions token.
- Local builds, secure token storage and existing release signing key are unchanged.
- Signed full and delta packages; delta contains only changed and new files.

### Quality assurance

53 offline tests passed, including commit-count direction, invalid responses, fork-parent checks and credential isolation. Live Windows layout and GitHub comparison still require testing.

---

# OSCam Patch-Manager 2.8.1

- Owner-only fork review and Sync fork browser shortcuts for speedy005/oscam-emu-new:master, with authenticated identity checks. Manual GitHub confirmation; no new write permissions. Signed delta from 2.8.0.

---

# OSCam Patch-Manager 2.8.0

- Remember Actions repository, branch and workflow selection; optional Windows Credential Manager token storage; hash-locked forced reinstall for runtime repair; signed 2.7.9 delta and full release.

---

# OSCam Patch-Manager 2.7.9

- Maintenance release: verify the signed 2.7.8 to 2.7.9 update path. No functional changes or key rotation.

---

# OSCam Patch-Manager 2.7.8 (2026-12-25)

- **Signing key rotation:** 2.7.8 uses a new Ed25519 release public key. Upgrading from 2.7.7 and earlier requires a one-time manual, verified installation; automatic signature verification remains enabled.
- **GitHub Actions: public mode by default.** Access published files via the existing downloader and check public workflow status without a GitHub account or token. Public requests cannot dispatch workflows.
- **Optional developer mode.** Authorized developers can select, explicitly dispatch and monitor existing workflows using their own repository, branch and token, with the confirmed run ID. No token is bundled or saved by the dialog.
- Local build, download and existing upload functions remain unchanged. All 27 offline tests passed; the project owner successfully tried the previous integration and public mode on Windows. Version 2.7.8 is prepared as a release candidate to be signed.

---

# OSCam Patch-Manager 2.7.7 (2026-12-23)

- **Official update path 2.7.4 → 2.7.7.** Use the built-in updater for the direct update or the signed full package for a new installation. The direct update preserves profiles, settings and stored credentials.
- **Create Patch** generates a Standard Git patch, including binary changes. It checks that the patch applies, reproduces the exact target tree and can be reversed.
- The automatic header records both commits. The author and email fields remain available. The patch keeps its generated name in the running application's directory. The log shows the full path.
- **Renew Patch**, **Speedy 802** and **Speedy 803** remain disabled. Only Standard patch creation is available.

---

# OSCam Patch-Manager 2.7.6 (2026-12-23)

- Test build for standard Git patches with automatic headers.

---

# OSCam Patch-Manager 2.7.4 (2026-12-21)

- On Windows and Linux, GitHub upload now verifies the completed r12082 patch without reapplying add-ons such as oscam-cccam-emu.patch.
- Both branches are checked separately before the joint upload. Standard stays free of Speedy additions. Speedy 802 excludes the extra TVCAS/Conax changes, while Speedy 803 retains them. The selected WebIF style is preserved.

---

# OSCam Patch-Manager 2.7.3 (2026-12-21)

- On Windows the application and its Git workspace or temporary clone can reside on different drives. Git must still confirm the exact repository root.
- After synchronization, checkout, pull or successful patch creation, the status compares the local commit with the verified source again. A different history still triggers a warning.
- System Monitor skips Linux loop devices and their partitions.
- When a file lock times out on Windows, the application closes the waiting handle and reports the timeout. The existing lock stays in place.
- Windows project backups now hash the original file bytes, preserving CRLF line endings and binary data when checking the preview against the archive. Migration also preserves every byte of existing ZIP files, patches and settings.
- The editor, patch checks, local copies and ZIP export use the latest generated patch in the user data folder, including after switching EMU versions or WebIF designs. The editor protects newer patches from being overwritten.
- The selection is saved. Standard includes the necessary WebIF form fix and no Speedy extras. Custom CSS is optional for both Speedy variants.

Standard · Original EMU 802 from oscam-mirror without local extensions, with original CSS.

Speedy EMU 802 · Shared extensions without the extra TVCAS/Conax emulator. The original Conax reader is retained.

Speedy EMU 803 · Shared extensions plus the additional TVCAS/Conax emulator.

Both Speedy variants include CCcam.cfg import and WebIF editing, ECM/CW logging, ECMBIN with icon, revised file diagnostics and mutex initialization even without Stream Relay.

Nagra-Tiger code is already in the r12081 OSCam reader. Inclusion depends on the build. Cards and devices have not been tested.

The reviewed Speedy branches for r12081 differ only in EMU_VERSION. This affects the displayed version, log and reader serial number. No additional fixes or compatibility benefits have been established.

- For r12082 both Git sources must agree. The patch manager checks the changed reader and test files, the version line and the parent before transferring the verified patch.

On the matching OSCam r12082 base, GNU `patch --fuzz=0` applied all 1001 hunks across the five patch combinations with no offsets or rejects. The archived 2.7.2 patch for r12081 applied exactly on r12081. On r12082, a dry run with the default GNU patch settings reported `fuzz 2` in `globals.h` because the `CS_VERSION` context line had changed. Git and the strict check rejected the patch. If the base differs, regenerate the patch for the matching commit.

---

# OSCam Patch-Manager 2.7.2 (2026-12-21)

- The OSCam revision picker follows master. A saved or pasted commit outside its history is rejected before checkout.
- AutoFix now handles the reviewed oscam-mirror master on r12081. The updated Speedy emu-802 and emu-803 snapshots are verified against their exact commits, OSCam base and trees.

---

# OSCam Patch-Manager 2.7.1 (2026-12-21)

- AutoFix resolves conflicts in four files for OSCam r12081 with Speedy `master` (EMU 802 and 803). A source mismatch or an unknown conflict still stops the build.
- Reader reloads retain OSCam’s error handling. ECMBIN reloads only after the reader list has been replaced successfully. WebIF saves the configuration before restarting readers and escapes displayed text.
- Windows launchers use CRLF, check for Python 3.10–3.15 and pass arguments through from any working directory. The installer accepts quoted paths.

---

# OSCam Patch-Manager 2.7.0 (2026-12-18)

- In file and folder dialogs, Qt uses the existing PNG for the computer icon when available in the hicolor theme. This avoids SVG buffer warnings on WSLg.
- The Windows installer uses short temporary paths for Python and pip and checks that the destination leaves enough room for rollback.
- The launcher and installer check GUI libraries including QtMultimedia and, on Linux, PulseAudio. The installer verifies the complete package lock by SHA256 and checks the new runtime before switching. The CLI adds `doctor --strict --gui`.
- The CLI command `doctor --strict` checks for Git 2.40 or later and tests both merge modes. Diagnostics now distinguish armv8l from ARM64.
- On verified OSCam r12079 sources, Speedy and Mirror can build EMU 802 and 803 without applying the CCcam add-on twice. Both WebIF templates are preserved. Unknown conflicts still stop the build.
- Manual EMU selection checks the repository, branch and commit together. Patch headers are independent of the interface language. Fixed project backup and restore on Windows and improved error contrast in the progress bar.
- The command line (CLI) works without a desktop. In the OSCam Control Center, Patch Doctor checks patches against commits, Git objects and SHA256 hashes without modifying source files.
- The main window and Control Center adapt to the available screen space. Under WSLg the computer icon uses the PNG variant on compatible hicolor themes to avoid SVG buffer warnings.
- The startup check recognises libxkbfile1 on Ubuntu 22.04. Git 2.40 or later must still pass both merge checks.
- Added platform- and Python-specific SHA256 dependency locks with hash-required, binary-only installation.
- The installer now stages a separate virtual environment, checks it before activation, keeps the previous environment as a backup and recovers interrupted migrations from a persistent journal.
- Existing user settings, backups and launchers are preserved. Unsafe symlinks, invalid locks, insufficient disk space and unsafe state permissions fail closed.
- If settings change during a read, the configuration preview reports a conflict and preserves the saved changes.

---

# OSCam Patch-Manager 2.6.1 (2026-12-14)

- Preparing a combined EMU 802 and 803 upload now preserves Git line endings on Windows. The export check still detects differences from the Git tree.
- Live Auto-Fix recognizes known Speedy master and Mirror master conflicts on r12076 and r12077 regardless of the language Git uses. Custom diff settings no longer affect patch creation. All 14 signed rules and source checks remain unchanged.
- System status LEDs now retain the off or static setting and the selected blink interval across restarts and updates. If saving fails, the slider returns to its last saved value.
- After startup, the revision and the welcome message flash together exactly three times, with a short tone on each flash. Changing the language does not replay the tones.
- Switching themes preserves the startup sound setting, volume and sound profiles. On Windows, background music resumes at the saved position in the correct track, even with paths saved by earlier versions.

---

# OSCam Patch-Manager 2.6.0 (2026-12-13)

- Patch creation for r12077 supports speedy005/master, emu-802, emu-803 and oscam-mirror/master. EMU 802 and 803 retain the CacheEx fixes with or without custom WebIF CSS.
- The Git check distinguishes a delayed sync from divergent histories. Unverified combinations remain blocked.
- Cleanup identifies affected files and folders, prevents overlapping operations and reports the result once. If regeneration fails, the previous patch and its .alt backup are preserved.

---

# OSCam Patch-Manager 2.5.9 (2026-12-13)

- Patch creation and local Git repository setup now display each log entry once.
- The progress bar handles percentage values correctly during Git operations and uploads.
- The joint EMU 802 and 803 upload recognises verified Speedy and Mirror sources from r12073 through r12076 with or without WebIF CSS. It no longer reapplies integrated CCcam extensions.

---

# OSCam Patch-Manager 2.5.8 (2026-12-13)

- Patch creation for EMU 802 and 803 supports the verified speedy005/master and oscam-mirror sources through r12076. The WebIF changes for HTTP keep-alive are preserved. Unknown conflicts stop patch creation.
- The selected EMU branch is matched to its repository. A conflicting version selection leaves the existing patch and backup intact.
- The system check and dashboard identify Windows 11 more reliably. The main log hides internal layout and click diagnostics while keeping all Git and compiler output visible.

---

# OSCam Patch-Manager 2.5.7 (2026-12-13)

- Live Auto-Fix now recognizes the verified oscam-mirror/oscam-emu source for r12076. Three new rules resolve WebIF, CCcam and ECM logging conflicts only for verified source revisions. All eleven existing rules remain in place. Unknown conflicts stop patch creation.
- The automatic Git check detects new commits even when the OSCam revision stays the same and distinguishes DNS, network, timeout and fetch errors.
- Create and refresh EMU 802 and 803 patches for r12076 with or without WebIF CSS. After confirmation, the background task checks application, the target tree, reversal and a test build.
- The inventory protects 68 feature files. Conflicts, a change of source or a failed check leave the previous patch and backup intact. Updates preserve custom patches and personal settings. Startup reads the LED preference without rewriting it.
- Seasonal Effects & Holiday Edition adds eight themes with original artwork and translated greetings. The app remembers automatic date selection, manual selection or off. Animation pauses during builds.
- High-contrast log colours adapt to light and dark themes. Standard output and errors retain timestamps and blank lines. Dialogs, tooltips and progress are available in six languages. Git and compiler diagnostics remain unchanged.

# OSCam Patch-Manager 2.5.6 (2026-12-12)

- Fixed a Windows startup crash in standalone Full ZIP installations. The Build Tool button uses the bundled launcher when the optional local Build Station is absent.
- Three conflict-rule drafts cover the reproduced OSCam r12049 EMU mirror import when merged with r12073. They require the exact commits, source trees, merge base, Git stages and expected results.
- The reported conflict is reproduced exactly with the mirror master commit bcce1a42. The complete conflict tree and all three Git stages match. Other source commits remain blocked even when their Git stages match.

# OSCam Patch-Manager 2.5.5 (2026-12-12)

- Live Auto-Fix supports two verified historical WebIF conflict patterns for EMU 802 and 803. Unknown conflicts still stop patch creation.
- Conflict logs include the source URL without credentials, branch, selected commit and Git merge base.
- The independently verified EMU 802 and 803 branch snapshots at r12073 can be selected directly. Source provenance checks still reject unverified commits.

# OSCam Patch-Manager 2.5.4 (2026-12-11)

- The Patch Manager requires Git 2.40 or later and tests both required merge modes. It automatically selects a compatible installation. If none is available, the launcher offers to install or update Git after confirmation.
- On Ubuntu 22.04 the launcher checks the configured APT sources and explains how to proceed if they offer only older Git versions.

# OSCam Patch-Manager 2.5.3 (2026-12-08)

- Settings let developers enter, test, replace and delete a dedicated fine-grained token for OSCam Git Sync. Verified tokens are stored exclusively in the operating system credential store.
- Patch application now separates Git object transfer from checkout. Known conflicts can be resolved using a signed rule archive. OSCam Git Sync is reserved for the verified developer account.
- OSCam r12073 is supported by a verified resolution for three conflicting files. The new upstream nice initialization and ECM recording are preserved.
- The verified WebIF conflict resolution also supports OSCam r12065. It checks Git conflict stages, file modes and the resulting blob independently of the revision number. Patch creation stops on unknown conflicts.

---

# OSCam Patch-Manager 2.5.2 (2026-12-08)

- The online updater runs downloads, signature verification, backups, installation and rollback in the background. The interface stays responsive and displays download progress. Windows online testing verified restart and orderly cancellation on timeout.

---

# OSCam Patch-Manager 2.5.1 (2026-12-08)

- Added files for patch generation and application (`oscam_patch_addons/oscam-r12064-webif-resolution.patch`).
- Changes to patch generation and application (`oscam_source_integration.py`, `patch_operations.py`).

---

# OSCam Patch-Manager 2.5.0 (2026-12-08)

- Automatic patch creation supports OSCam r12064 for EMU 802 and 803. The reviewed WebIF resolution preserves upstream reader saving, escaping and API output, along with CCcam import, ECM logging and ECMBIN.
- A full Streamboard clone now has up to 120 seconds.

---

# OSCam Patch-Manager 2.4.9 (2026-12-08)

- The optional Include WebIF design in patch setting adds selected GitHub or local CSS to the regular EMU 802/803 patch when creating or renewing it. It is off by default and stored in config.json.
- WebIF Styles removed CSS replacement in source directories and the source directory and OSCam/EMU variant selectors.
- WebIF Styles loads CSS from GitHub and local files. Receiver profiles support FTP, FTPS and SFTP, protected password storage, encrypted backups and optional activation through httpcss.
- Receiver profiles can be created, edited, duplicated and deleted. The interface shows the profile count and restores the last selected profile on the next launch.
- The maximizable HTML/CSS preview shows Status, Readers, Services, Configuration and Logs for GitHub styles and local CSS files. It embeds banners, blocks external requests and runs without JavaScript.
- The Windows, Linux and WSL2 launchers check Python, Git and the application's dependencies. Missing packages are installed after confirmation. The WebEngine runtime matches the Qt patch version.
- Signed updates keep the installed version marker in sync and preserve executable shell launchers. Rollback restores the previous version marker.
- The Windows first-start check uses shorter paths for the Python runtime and temporary package files so Qt WebEngine can install without changing the Windows long-path setting.
- All application launch paths check dependencies before opening the GUI, including direct Python launches and the restart after an update. Broken imports can be repaired after confirmation.
- The receiver folder picker finds the standard OSCam, iCAM and EMU configuration folders that are accessible via FTP or SFTP. Custom paths remain available, and CSS uploads require explicit confirmation of the destination.
- Receiver profiles show whether a password is saved. Leaving the field empty keeps the saved password. The WebIF Styles window can be resized and maximized.
- Receiver profiles and WebIF Styles selections are now saved in config.json. Existing profiles are imported and passwords remain in the system credential store. FTP errors identify the failed step, and servers without MLSD can use LIST.
- Receiver directory paths with and without a trailing slash are accepted. FTP and SFTP use normalized paths for configuration files, uploads and backups.
- Live FTP and SFTP tests on a receiver verified CSS upload, encrypted backups, httpcss and byte-for-byte restoration in separate test directories. OSCam was not restarted.

---

# OSCam Patch-Manager 2.4.8 (2026-12-08)

- Consistent, high-contrast icons for buttons in the main window and dialogs. Icons scale with the interface and remain visible in light and dark colour schemes and on hover.

---

# OSCam Patch-Manager 2.4.7 (2026-12-07)

- A new button before Scaling shows the active EMU version. The saved 802 or 803 selection applies to Create Patch and Renew Patch. EMU 803 is still the default. Both variants include the local OSCam extensions.
- Copy patch to S3 backs up the existing S3 patch and copies the last generated patch. Version changes across restarts, patch actions and target trees, and S3 backup and copy were verified on Windows and Linux.
- GitHub patch files for EMU 802 and 803 are managed separately. Only an 803 upload also updates the existing default link. Online patch download offers both variants and checks the version, completeness, and diff format.
- The GitHub source upload verifies EMU 802 and 803 against the same OSCam base. After confirmation it updates both source branches atomically. The workflow generates all three patch files, while the upload preserves master and the default download links.
- Source provenance verification recognises the integrated OSCam revision after GitHub workflow-only commits. Older revisions and unverified source changes are still rejected.
- Patch generation, source upload, and the GitHub workflow compare Streamboard and the GitHub mirror and use the same verified current OSCam base for both EMU variants. An outdated, diverged, or unverifiable base blocks upload. An upstream change before the workflow pushes preserves the existing patch files.
- Patch generation for OSCam r12049 automatically resolves the verified WebIF conflict while preserving upstream escaping and all six ECM logging fields. Unrecognised file states are still rejected. EMU 802 and 803 were applied and compiled with and without SSL.

---

# OSCam Patch-Manager 2.4.6 (2026-12-06)

- Fixed the target-tree mismatch when applying a patch on Windows. The Git index now takes file modes, including those of newly added files, directly from the patch. Exact target-tree validation remains enabled.
- Standard and EMU patches were created and applied successfully on Windows and Linux. In each case, the actual Git tree matched the expected target tree.

---

# OSCam Patch-Manager 2.4.5 (2026-12-06)

- Fixed the JSON configuration fallback during patch creation. A local `json` import could abort the operation before `oscam-emu.patch` was written.
- Fixed the completion message in the GUI. A failed operation no longer reports success, sets progress to 100%, or attempts to open the missing patch.

---

# OSCam Patch-Manager 2.4.4 (2026-12-06)

- Six new global options under **Config → Global → Logging** in the r12034 WebIF. OSCam saves them in the `[global]` section of `oscam.conf`.
- **ECM/CW recording.** `Ecmcw log dir`, `Record ecm start byte`, and `Record ecm end byte` select the output directory and ECM byte range for text recordings.
- **ECMBIN reader.** `Bin folder`, `Ecmbin start byte`, and `Ecmbin end byte` select the binary input directory and byte range. Reload the readers to apply changes.
- EMM logging continues to use the existing `emmlogdir` setting and output path.
- The automatic CCcam-WebIF patch integration passed Qt Create and Renew tests without duplicate changes. Standard, EMU, and AIO passed live HTTP tests, and SSL passed the live HTTPS test.
- The Files menu shows CCcam.cfg whenever import support is compiled in. Opening and saving the file in the OSCam configuration directory require WebIF credentials. Read-only mode still blocks saving.

---

# OSCam Patch-Manager 2.4.3 (2026-12-06)

- Changes to the startup screen (`dialogs_splash.py`).
- Changes to patch generation and application (`oscam-emu.patch`, `oscam_patch_addons/README.md`, `oscam_patch_addons/preimages.pack`, `oscam_source_integration.py`).
- Added files for patch generation and application (`oscam_patch_addons/oscam-cccam-webif.patch`).

---

# OSCam Patch-Manager 2.4.2 (2026-12-06)

- Changes to documentation (`README.md`).

---

# OSCam Patch-Manager 2.3.9 (2026-12-06)

- The splash screen displays the current app version from `APP_VERSION` in all six designs. The Matrix version line keeps its position and colors. In Nebula the version stays clear of the moving logo.

---

# OSCam Patch-Manager 2.3.8 (2026-12-06)

## OSCam r12034 and EMU 803

- Patch generation automatically integrates TVCAS/Conax support and CCcam.cfg import into the selected OSCam source using Git's three-way merge. The generator detects changes already present and keeps the last validated patch if it encounters a conflict.
- The generator sets EMU 803 after both add-ons apply successfully to EMU 802. It verifies the applied patch against the expected Git tree before replacing the output.
- CCcam.cfg import can be enabled in the global configuration. Reload readers to apply the reconnect limits to imported C readers.

## Signed desktop updates

- Before installing an update, the updater verifies the SHA256 manifest signature, the ZIP's SHA256 checksum, and the ZIP signature against the pinned Ed25519 public key. It uses a delta for the installed version or falls back to the signed full ZIP when a compatible delta is unavailable.
- Signed deletion lists apply to the specified base version and remove only eligible files whose contents still match. Rollback restores removed and replaced files if installation fails.

---

# OSCam Patch-Manager 2.3.7

## OSCam r12033 – source integration and GitHub upload

- Automatic three-way merging preserves upstream source changes and EMU customizations. Verified references support the tested case of unrelated Git histories; merge conflicts safely abort integration.
- Patch application and upload verify the exact source tree and base commit. GitHub uploads preserve OSCam ancestry, README, banner and workflows; identical trees skip redundant uploads or restore missing ancestry.
- Fixed Git line endings and WebIF TLS handshake/request handling with bounded waits; EMU request limit: 204800 bytes.
- Verified on Windows GUI, with standard and CacheEX-AIO builds, five uploader security tests and an independently verified production upload. Revision `2.26.12-12033-802`; patch size reduced from approximately 456 KB to 364.76 KB.

## Update dialog

- The scrollable update dialog loads the release notes from GitHub in the selected application language. English is used when the translation is unavailable. Updates remain available without a changelog.

## Patch creation, import and application

- OSCam source patches handle mode 160000 Gitlink blocks regardless of the path. The `wiki` submodule and other existing submodules retain their revisions.
- Source code, file mode and binary changes are preserved. Patches consisting only of Gitlinks and detected file type changes are rejected.
- If switching to the patched repository fails, rollback restores the previous working copy.

## SpeedyNitro 0.1.3

- The Windows button supports signed updates from 0.1.1 and 0.1.2, reports progress and errors, and opens the browser after the HTTP check succeeds.
- Target verification binds the signature, commit, archive, manifest and startup process. The update transaction backs up the program and data and supports recovery and rollback.
- Signed release 0.1.3 fixes dashboard resource paths, navigation and language switching. SHA256-verified Vu+ ARM toolchains automatically receive the required OpenSSL and libatomic dependencies.

## Update compatibility

- The ZIP retains the `oscam_patch_manager_new-master/` root. GitHub's update check reads version `2.3.7` from the version file.
- The desktop updater protects existing Speedy directories and settings. The new button loads its SHA256-pinned PYZ from `oscam_build_station/release_bootstrap/`.
