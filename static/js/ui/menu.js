export function addMenuItem(dropdown, text, danger, action) {
  const btn = document.createElement("button");
  btn.className = "room-menu-item";
  if (danger) btn.classList.add("room-menu-item-danger");
  btn.textContent = text;
  btn.onclick = async (e) => {
    e.stopPropagation();
    dropdown.style.display = "none";
    await action();
  };
  dropdown.appendChild(btn);
}
