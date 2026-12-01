document.querySelectorAll("[data-filter]").forEach(button => {
  button.addEventListener("click", () => {
    const group = button.dataset.filter;
    document.querySelectorAll("[data-group]").forEach(card => {
      card.hidden = group !== "全部" && card.dataset.group !== group;
    });
    document.querySelectorAll("[data-filter]").forEach(other => {
      other.setAttribute("aria-pressed", String(other === button));
    });
  });
});

const budget = document.querySelector("#budget");
if (budget) {
  const observations = [
    [80, 0.400, 0.465], [120, 0.425, 0.525],
    [200, 0.347, 0.477], [400, 0.250, 0.373]
  ];
  const update = () => {
    const [tokens, cicl, rag] = observations[Number(budget.value)];
    document.querySelector("#budget-value").textContent = tokens + " tokens";
    document.querySelector("#budget-result").textContent =
      "CICL " + cicl.toFixed(3) + " · VanillaRAG " + rag.toFixed(3) +
      " · 差 " + (cicl - rag).toFixed(3);
  };
  budget.addEventListener("input", update);
  update();
}

const lossWeight = document.querySelector("#loss-weight");
if (lossWeight) {
  const update = () => {
    const weight = Number(lossWeight.value);
    document.querySelector("#loss-value").textContent = weight;
    document.querySelector("#net-value").textContent =
      "每百题净效用 " + (12 - 9 * weight).toFixed(2);
  };
  lossWeight.addEventListener("input", update);
  update();
}
