import * as dom from "../core/dom-cache.js";

dom.settingsBtn.onclick = (e) => {
  e.stopPropagation();
  dom.settingsDropdown.classList.toggle("hidden");
};

document.addEventListener("click", (e) => {
  dom.settingsDropdown.classList.add("hidden");

  if (
    !e.target.closest(".room-menu-btn") &&
    !e.target.closest(".room-menu-dropdown")
  ) {
    document
      .querySelectorAll(".room-menu-dropdown")
      .forEach((d) => (d.style.display = "none"));
  }
});

dom.membersModalClose.onclick = () => dom.membersModal.classList.add("hidden");
dom.membersModal.onclick = (e) => {
  if (e.target === dom.membersModal) dom.membersModal.classList.add("hidden");
};
