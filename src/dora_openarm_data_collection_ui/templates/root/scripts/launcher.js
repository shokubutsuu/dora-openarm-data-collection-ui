// Fork only: this UI runs under the desktop launcher (launcher.py). Quit
// needs nothing here: the server tells the launcher.
{
  const launcherUrl = {{ launcher.url | tojson }};
  if (window.parent !== window) {
    // In the launcher's iframe, an action must not add a page to the
    // history: Back would go through the task screens instead of being
    // caught by the launcher's page. So a form is sent by fetch() and the
    // page is replaced by the response.
    let pending = false;
    const send = async (form) => {
      if (pending) return;
      pending = true;
      const url = new URL(form.action, location.href);
      if (form.method.toLowerCase() === "get") {
        url.search = new URLSearchParams(new FormData(form)).toString();
        location.replace(url);
        return;
      }
      try {
        const response = await fetch(url, {method: "POST", body: new FormData(form)});
        if (!response.ok) throw new Error(response.statusText);
        location.replace(response.url);
      } catch (error) {
        pending = false;
        window.alert({{ t("action_unconfirmed") | tojson }});
      }
    };
    // actions.js submits forms with submit(), which fires no "submit".
    HTMLFormElement.prototype.submit = function () { send(this); };
    document.addEventListener("submit", (event) => {
      // actions.js quits by fetch() already.
      if (event.target.id === "quit-form") return;
      event.preventDefault();
      send(event.target);
    }, true);
  } else {
    // In a tab of its own, the stopped screens lead back to the launcher,
    // which keeps the dataflow's log.
    for (const id of ["connection-lost", "quit-done"]) {
      const link = document.createElement("a");
      link.className = "launcher-link";
      link.href = launcherUrl;
      link.textContent = {{ t("back_to_launcher") | tojson }};
      document.getElementById(id).append(link);
    }
  }
}
