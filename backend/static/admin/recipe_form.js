document.addEventListener("DOMContentLoaded", () => {
  const bindDynamicList = (btnId, containerId, tplId) => {
    const btn = document.getElementById(btnId);
    const container = document.getElementById(containerId);
    const tpl = document.getElementById(tplId);
    if (!btn || !container || !tpl) return;
    btn.addEventListener("click", () => {
      container.appendChild(tpl.content.cloneNode(true));
    });
    container.addEventListener("click", (event) => {
      const target = event.target;
      if (target instanceof HTMLElement && target.classList.contains("remove-row-btn")) {
        target.closest(".row")?.remove();
      }
    });
  };

  bindDynamicList("add-ingredient-btn", "ingredients-container", "ingredient-row-template");
  bindDynamicList("add-step-btn", "steps-container", "step-row-template");

  const fileInput = document.getElementById("admin-images-input");
  const previewBox = document.getElementById("new-images-preview");
  if (!fileInput || !previewBox) return;

  fileInput.addEventListener("change", () => {
    previewBox.innerHTML = "";
    Array.from(fileInput.files || []).forEach((file, idx) => {
      const col = document.createElement("div");
      col.className = "col-md-3";
      const img = document.createElement("img");
      img.className = "preview-thumb rounded mb-1";
      img.src = URL.createObjectURL(file);
      const wrap = document.createElement("div");
      wrap.className = "form-check";
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "default_image_choice";
      radio.value = `new:${idx}`;
      radio.className = "form-check-input";
      radio.id = `def_new_${idx}`;
      if (idx === 0 && !document.querySelector("input[name='default_image_choice']:checked")) {
        radio.checked = true;
      }
      const label = document.createElement("label");
      label.className = "form-check-label small";
      label.htmlFor = radio.id;
      label.textContent = "По умолчанию";
      wrap.append(radio, label);
      col.append(img, wrap);
      previewBox.appendChild(col);
    });
  });
});
