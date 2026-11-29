"""Voice-to-Text Conversion: buka gate client-side pada tombol dan jalur transkripsi."""
from ..integration.premium_feature_gates import patch_local_premium_checks

TARGETS = ("ui/Components/TranscribeButton.java",)


def patch_transcribe_button(source: str) -> str:
    source = patch_local_premium_checks(source, (
        ("UserConfig.getInstance(parent.getMessageObject().currentAccount).isPremium()",
         "TeleBetaFreemium.hasAllAccess(parent.getMessageObject().currentAccount)", 1),
        ("UserConfig.getInstance(account).isPremium()",
         "TeleBetaFreemium.hasAllAccess(account)", 1),
    ))

    # Only the lock-visibility gate belongs to the Freemium UI patch.
    # Keep isStale() tied to the real Premium/trial state so local
    # transcriptions are not incorrectly treated as stale for all-access users.
    marker = "public static boolean showTranscribeLock(MessageObject messageObject) {"
    if source.count(marker) != 1:
        raise RuntimeError(
            "Voice-to-Text patch anchor mismatch: expected one showTranscribeLock method, "
            f"found {source.count(marker)}"
        )

    prefix, method = source.split(marker, 1)
    old = "UserConfig.getInstance(messageObject.currentAccount).isPremium()"
    new = "TeleBetaFreemium.hasAllAccess(messageObject.currentAccount)"
    old_count = method.count(old)
    new_count = method.count(new)
    if old_count == 1:
        method = method.replace(old, new, 1)
    elif old_count == 0 and new_count == 1:
        pass
    else:
        raise RuntimeError(
            "Voice-to-Text lock gate anchor mismatch: expected one occurrence, "
            f"found old={old_count}, new={new_count}"
        )
    return prefix + marker + method
