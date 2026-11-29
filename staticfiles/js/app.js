// Helper for copying share links to clipboard
function copyToClipboard(text, triggerBtn) {
    if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(onSuccess, onFallback);
    } else {
        onFallback();
    }

    function onSuccess() {
        if (triggerBtn) {
            const originalText = triggerBtn.innerHTML;
            triggerBtn.innerHTML = `✓ Copied!`;
            triggerBtn.classList.add('bg-emerald-600', 'text-white');
            setTimeout(() => {
                triggerBtn.innerHTML = originalText;
                triggerBtn.classList.remove('bg-emerald-600', 'text-white');
            }, 2000);
        }
    }

    function onFallback() {
        const textArea = document.createElement("textarea");
        textArea.value = text;
        textArea.style.position = "fixed";
        textArea.style.left = "-999999px";
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        try {
            document.execCommand('copy');
            onSuccess();
        } catch (err) {
            console.error('Failed to copy', err);
        }
        textArea.remove();
    }
}
