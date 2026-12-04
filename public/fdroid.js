// Android phones get the link that opens F-Droid; anywhere else the button goes to the QR code to scan with a phone.
if (/Android/i.test(navigator.userAgent)) for (const a of document.querySelectorAll("a[data-fdroid]")) a.href = a.dataset.fdroid;
