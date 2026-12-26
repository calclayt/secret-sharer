const form = document.querySelector("#create-form");
const button = document.querySelector("#create-button");
const link = document.querySelector("#link");
const message = document.querySelector("#message");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  message.textContent = "";
  button.disabled = true;

  try {
    const response = await fetch("/api/secrets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        secret: document.querySelector("#secret").value,
        expires_in: document.querySelector("#expires-in").value,
      }),
    });
    if (!response.ok) throw new Error(`Status ${response.status}`);

    const { token } = await response.json();
    link.value = `${location.origin}/s#${token}`;
    form.reset();
    form.hidden = true;
    document.querySelector("#result").hidden = false;
  } catch {
    message.textContent = "Could not create the link. Please try again.";
  } finally {
    button.disabled = false;
  }
});

document.querySelector("#copy-button").addEventListener("click", async () => {
  await navigator.clipboard.writeText(link.value);
  message.textContent = "Copied.";
});