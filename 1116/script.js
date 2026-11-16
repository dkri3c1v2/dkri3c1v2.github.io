const expenseForm = document.getElementById("expense-form");

if (expenseForm) {
  const expenseList = document.getElementById("expense-list");
  const totalText = document.getElementById("expense-total");
  const emptyMessage = document.getElementById("empty-message");
  const storageStatus = document.getElementById("storage-status");
  const storageKey = "university-survival-guide-expenses";
  let expenses = [];

  try {
    const saved = JSON.parse(localStorage.getItem(storageKey) || "[]");
    if (Array.isArray(saved)) {
      expenses = saved.filter(function (expense) {
        return expense && typeof expense.item === "string" && expense.item.trim() !== "" &&
          typeof expense.amount === "number" && Number.isFinite(expense.amount) && expense.amount > 0;
      });
    }
  } catch (error) {
    storageStatus.textContent = "先前的記帳資料無法讀取；建議重新嘗試。";
  }

  function saveExpenses() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(expenses));
    } catch (error) {
      storageStatus.textContent = "此瀏覽器無法儲存記帳資料；建議換一個瀏覽器。";
    }
  }

  function renderExpenses() {
    expenseList.replaceChildren();

    expenses.forEach(function (expense, index) {
      const row = document.createElement("tr");
      const itemCell = document.createElement("td");
      const amountCell = document.createElement("td");
      const actionCell = document.createElement("td");
      const deleteButton = document.createElement("button");

      itemCell.textContent = expense.item;
      amountCell.textContent = expense.amount.toFixed(2);
      deleteButton.textContent = "刪除";
      deleteButton.type = "button";

      deleteButton.addEventListener("click", function () {
        expenses.splice(index, 1);
        saveExpenses();
        renderExpenses();
      });

      actionCell.appendChild(deleteButton);
      row.appendChild(itemCell);
      row.appendChild(amountCell);
      row.appendChild(actionCell);
      expenseList.appendChild(row);
    });

    const total = expenses.reduce(function (sum, expense) {
      return sum + expense.amount;
    }, 0);
    totalText.textContent = total.toFixed(2);
    emptyMessage.hidden = expenses.length > 0;
  }

  renderExpenses();

  expenseForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const itemInput = document.getElementById("expense-item");
    const amountInput = document.getElementById("expense-amount");
    const item = itemInput.value.trim();
    const amount = Number(amountInput.value);

    if (item === "" || !Number.isFinite(amount) || amount <= 0) return;

    expenses.push({ item: item, amount: amount });
    saveExpenses();
    renderExpenses();
    expenseForm.reset();
  });
}

const quizForm = document.getElementById("quiz-form");

if (quizForm) {
  quizForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const q1 = document.querySelector('input[name="q1"]:checked');
    const q2 = document.querySelector('input[name="q2"]:checked');
    const q3 = document.querySelector('input[name="q3"]:checked');
    const result = document.getElementById("quiz-result");

    if (!q1 || !q2 || !q3) {
      result.textContent = "要全部都回答成能送出喔~";
      return;
    }

    let score = 0;
    if (q1.value === "b") score++;
    if (q2.value === "a") score++;
    if (q3.value === "a") score++;

    if (score === 3) {
      result.textContent = "答對 3 題，恭喜成為乞丐大師！";
    } else {
      result.textContent = "答對 " + score + " 題，共 3 題。可以看看乞丐超人時光頁，再試一次。";
    }
  });
}
