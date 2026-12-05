document.addEventListener("DOMContentLoaded", () => {
  const add = document.getElementById("add-item");
  if (add) {
    add.addEventListener("click", () => {
      const row = document.createElement("div");
      row.className = "item-input";
      row.innerHTML = '<input name="item_name[]" required placeholder="Item name"><input name="item_target[]" type="number" min="1" required placeholder="Target quantity">';
      document.getElementById("item-list").appendChild(row);
    });
  }
});
