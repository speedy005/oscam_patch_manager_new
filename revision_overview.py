"""Read-only revision summary for the creation-method chooser."""
import re

from patch_automation_text import message

_TEXT = {
    "de": ("Letzte Prüfung", "Online-Basis", "Lokaler HEAD", "Nicht geprüft",
           "Prüfung läuft – bitte warten.", "Kein lokales Checkout.",
           "Online- und lokaler Stand stimmen überein.", "Neuere Online-Basis verfügbar.",
           "Online-Basis bestätigt; lokale Basis fehlt.",
           "Für die bisherige Methode ist eine lokale Basis erforderlich. Keine automatische Auswahl.",
           "Revisionsstatus prüfen", "Revisionsprüfung gestartet. Bitte nach Abschluss erneut öffnen."),
    "en": ("Last check", "Online base", "Local HEAD", "Not verified",
           "Checking – please wait.", "No local checkout.",
           "Online and local revisions match.", "Newer online base available.",
           "Online base verified; local base missing.",
           "The existing method requires a local base. No automatic selection.",
           "Check revision status", "Revision check started. Reopen when it finishes."),
    "it": ("Ultimo controllo", "Base online", "HEAD locale", "Non verificato",
           "Controllo in corso – attendere.", "Checkout locale assente.",
           "Le revisioni online e locale coincidono.", "Base online più recente disponibile.",
           "Base online verificata; base locale assente.",
           "Il metodo esistente richiede una base locale. Nessuna selezione automatica.",
           "Verifica revisioni", "Controllo avviato. Riaprire al termine."),
    "pl": ("Ostatnia kontrola", "Baza online", "Lokalny HEAD", "Niezweryfikowano",
           "Trwa kontrola – proszę czekać.", "Brak lokalnej kopii roboczej.",
           "Rewizje online i lokalna są zgodne.", "Dostępna nowsza baza online.",
           "Baza online zweryfikowana; brak lokalnej bazy.",
           "Dotychczasowa metoda wymaga lokalnej bazy. Bez automatycznego wyboru.",
           "Sprawdź rewizje", "Rozpoczęto kontrolę. Otwórz ponownie po zakończeniu."),
    "tr": ("Son kontrol", "Çevrimiçi taban", "Yerel HEAD", "Doğrulanmadı",
           "Kontrol sürüyor – lütfen bekleyin.", "Yerel checkout yok.",
           "Çevrimiçi ve yerel revizyonlar aynı.", "Daha yeni çevrimiçi taban var.",
           "Çevrimiçi taban doğrulandı; yerel taban yok.",
           "Mevcut yöntem yerel taban gerektirir. Otomatik seçim yok.",
           "Revizyonları kontrol et", "Kontrol başladı. Bitince tekrar açın."),
    "gr": ("Τελευταίος έλεγχος", "Online βάση", "Τοπικό HEAD", "Μη επαληθευμένο",
           "Έλεγχος σε εξέλιξη – περιμένετε.", "Δεν υπάρχει τοπικό checkout.",
           "Η online και η τοπική αναθεώρηση συμπίπτουν.", "Νεότερη online βάση διαθέσιμη.",
           "Η online βάση επαληθεύτηκε· λείπει η τοπική βάση.",
           "Η υπάρχουσα μέθοδος απαιτεί τοπική βάση. Χωρίς αυτόματη επιλογή.",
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
            reason = message(lang, result.state)
    return f"{title}: {reason}\n{online}: {remote_label}\n{local}: {local_label}\n\n{hint}"
