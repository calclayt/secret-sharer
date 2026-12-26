const button = document.querySelector("#reveal-button");
const secret = document.querySelector("#secret");
const message = document.querySelector("#message");

if (!location.hash) {
  message.textContent = "This link is incomplete. Ask the sender for a new one.";
  button.disabled = true;
}

window.addEventListener("hashchange", () => location.reload());

button.addEventListener("click", async () => {
  const token = location.hash.slice(1);
  message.textContent = "";
  button.disabled = true;

  try {
    const response = await fetch("/api/secrets/reveal", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token }),
    });
    if (response.status === 404) {
      const { detail } = await response.json();
      message.textContent = detail;
      return;
    }
    if (!response.ok) throw new Error(`Status ${response.status}`);

    const data = await response.json();
    secret.textContent = data.secret;
    secret.hidden = false;
    button.hidden = true;
    history.replaceState(null, "", "/s");
  } catch {
    message.textContent = "Could not reveal the secret. Please try again.";
    button.disabled = false;
  }
});
