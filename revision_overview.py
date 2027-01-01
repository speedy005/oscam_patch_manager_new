"""Read-only revision summary for the creation-method chooser."""
import re

from oscam_revision import comparison_reason, mirror_status

_TEXT = {
    "es": ("Última comprobación", "Base en línea", "HEAD local", "Sin verificar",
           "Comprobación en curso", "Sin copia local", "Las revisiones coinciden.",
           "Hay una base más reciente.", "Base verificada, falta la copia local.",
           "No se selecciona una revisión automáticamente. El método clásico usa un repositorio temporal si la carpeta falta o está vacía.",
           "Comprobar revisiones", "Comprobación iniciada. Vuelve a abrir al finalizar."),
    "pt": ("Última verificação", "Base online", "HEAD local", "Por verificar",
           "Verificação em curso", "Sem cópia local", "As revisões coincidem.",
           "Existe uma base mais recente.", "Base verificada, falta a cópia local.",
           "A revisão não é selecionada automaticamente. O método clássico usa um repositório temporário se a pasta não existir ou estiver vazia.",
           "Verificar revisões", "Verificação iniciada. Volte a abrir no final."),
    "de": ("Letzte Prüfung", "Online-Basis", "Lokaler HEAD", "Nicht geprüft",
           "Prüfung läuft – bitte warten.", "Kein lokales Checkout.",
           "Online- und lokaler Stand stimmen überein.", "Neuere Online-Basis verfügbar.",
           "Online-Basis bestätigt; lokale Basis fehlt.",
           "Keine automatische Auswahl einer Revision. Bei fehlendem oder leerem Arbeitsordner nutzt die klassische Methode ein temporäres Git-Repository.",
           "Revisionsstatus prüfen", "Revisionsprüfung gestartet. Bitte nach Abschluss erneut öffnen."),
    "en": ("Last check", "Online base", "Local HEAD", "Not verified",
           "Checking – please wait.", "No local checkout.",
           "Online and local revisions match.", "Newer online base available.",
           "Online base verified; local base missing.",
           "No revision is selected automatically. Classic creation uses a temporary Git repository if the workspace is missing or empty.",
           "Check revision status", "Revision check started. Reopen when it finishes."),
    "it": ("Ultimo controllo", "Base online", "HEAD locale", "Non verificato",
           "Controllo in corso – attendere.", "Checkout locale assente.",
           "Le revisioni online e locale coincidono.", "Base online più recente disponibile.",
           "Base online verificata; base locale assente.",
           "Nessuna revisione viene selezionata automaticamente. Se la cartella di lavoro manca o è vuota, il metodo classico usa un repository Git temporaneo.",
           "Verifica revisioni", "Controllo avviato. Riaprire al termine."),
    "pl": ("Ostatnia kontrola", "Baza online", "Lokalny HEAD", "Niezweryfikowano",
           "Trwa kontrola – proszę czekać.", "Brak lokalnej kopii roboczej.",
           "Rewizje online i lokalna są zgodne.", "Dostępna nowsza baza online.",
           "Baza online zweryfikowana; brak lokalnej bazy.",
           "Rewizja nie jest wybierana automatycznie. Jeśli katalog roboczy nie istnieje lub jest pusty, metoda klasyczna używa tymczasowego repozytorium Git.",
           "Sprawdź rewizje", "Rozpoczęto kontrolę. Otwórz ponownie po zakończeniu."),
    "tr": ("Son kontrol", "Çevrimiçi taban", "Yerel HEAD", "Doğrulanmadı",
           "Kontrol sürüyor – lütfen bekleyin.", "Yerel checkout yok.",
           "Çevrimiçi ve yerel revizyonlar aynı.", "Daha yeni çevrimiçi taban var.",
           "Çevrimiçi taban doğrulandı; yerel taban yok.",
           "Revizyon otomatik seçilmez. Çalışma klasörü yoksa veya boşsa klasik yöntem geçici bir Git deposu kullanır.",
           "Revizyonları kontrol et", "Kontrol başladı. Bitince tekrar açın."),
    "gr": ("Τελευταίος έλεγχος", "Online βάση", "Τοπικό HEAD", "Μη επαληθευμένο",
           "Έλεγχος σε εξέλιξη – περιμένετε.", "Δεν υπάρχει τοπικό checkout.",
           "Η online και η τοπική αναθεώρηση συμπίπτουν.", "Νεότερη online βάση διαθέσιμη.",
           "Η online βάση επαληθεύτηκε· λείπει η τοπική βάση.",
           "Δεν επιλέγεται αυτόματα αναθεώρηση. Αν ο φάκελος εργασίας λείπει ή είναι κενός, η κλασική μέθοδος χρησιμοποιεί προσωρινό αποθετήριο Git.",
           "Έλεγχος αναθεωρήσεων", "Ο έλεγχος ξεκίνησε. Ανοίξτε ξανά όταν ολοκληρωθεί."),
}


def _text(lang):
    code = str(lang).lower()[:2]
    return _TEXT.get("gr" if code == "el" else code, _TEXT["en"])


def refresh_labels(lang):
    return _text(lang)[10:12]


def _valid(rev, commit):
    return (isinstance(rev, str) and isinstance(commit, str)
            and re.fullmatch(r"[0-9]{1,10}", rev) is not None
            and re.fullmatch(r"[0-9a-f]{40}", commit) is not None)


def revision_overview(result, lang, *, pending=False):
    """Describe the last observation, never choose or modify a revision."""
    title, online, local, unknown, checking, absent, current, update, missing, hint, _, _ = _text(lang)
    remote_label = local_label = reason = unknown
    if pending:
        reason = checking
    elif result is not None:
        local_valid = _valid(result.local_rev, result.local)
        remote_valid = (_valid(result.remote_rev, result.remote)
                        and result.heads == (result.remote, result.remote))
        valid_local_missing = result.state == "local" and not result.local and not result.local_rev
        if local_valid:
            local_label = f"r{result.local_rev} · {result.local[:10]}"
        elif valid_local_missing:
            local_label = absent
        if remote_valid and valid_local_missing:
            remote_label = f"r{result.remote_rev} · {result.remote[:10]}"
            reason = missing
        elif remote_valid and local_valid:
            same = result.local == result.remote and result.local_rev == result.remote_rev
            newer = result.local != result.remote and int(result.remote_rev) >= int(result.local_rev)
            if (result.state == "current" and same) or (result.state == "update" and newer):
                remote_label = f"r{result.remote_rev} · {result.remote[:10]}"
                reason = current if same else update
        if reason == unknown and result.state in ("dns", "network", "timeout", "fetch",
                                                   "invalid", "history", "changed", "sync_pending"):
            reason = comparison_reason(result, lang)
        preview = mirror_status(result, lang)
        if preview:
            reason = preview[0]
            remote_label = f"r{result.mirror_preview.revision} · {result.mirror_preview.commit[:10]}"
    if (not pending and result is not None and len(result.heads)==2
            and all(isinstance(h,str) and re.fullmatch("[a-f0-9]{40}",h) for h in result.heads)):
        first, second = result.heads
        remote_label += f"\nStreamboard HEAD · {first[:12]} {'=' if first==second else '≠'} GitHub HEAD · {second[:12]}"
    return f"{title}: {reason}\n{online}: {remote_label}\n{local}: {local_label}\n\n{hint}"
