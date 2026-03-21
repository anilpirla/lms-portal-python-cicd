// RefreshCaptchButton

<script>

function refreshCaptcha() {

fetch("/refresh_captcha")
.then(response => response.json())
.then(data => {
document.getElementById("captcha-text").innerText = data.captcha;
});

}

</script>