let selectedIngredients = [];
let totalPrice = 0;

function addIngredient(name, price, category, button) {
  const existing = selectedIngredients.find(item => item.name === name);

  // Bun limit: allow max 2 buns total
  if (category === "bun") {
    const bunItems = selectedIngredients.filter(item => item.category === "bun");
    const totalBunCount = bunItems.reduce((sum, item) => sum + item.quantity, 0);

    if (totalBunCount >= 2 && !existing) {
      alert("You can select only up to 2 buns.");
      button.disabled = true;
      return;
    }

    if (existing && existing.quantity >= 2) {
      alert("You can add maximum 2 buns of the same type.");
      button.disabled = true;
      return;
    }
  }

  // Combined 2 from veg and nonveg
  else if (category === "veg" || category === "nonveg") {
    const vegNonVegItems = selectedIngredients.filter(item => item.category === "veg" || item.category === "nonveg");
    const totalTypes = vegNonVegItems.length;

    if (!existing && totalTypes >= 3) {
      alert("You can select only 3 ingredients from veg and non-veg combined.");
      button.disabled = true;
      return;
    }

    if (existing && existing.quantity >= 3) {
      alert("You can add maximum 3 quantities per ingredient.");
      button.disabled = true;
      return;
    }
  }

  // Cheese rule: max 2 types, each max 3
  else if (category === "cheese") {
    const cheeseItems = selectedIngredients.filter(item => item.category === "cheese");
    const totalCheeseTypes = cheeseItems.length;

    if (!existing && totalCheeseTypes >= 3) {
      alert("You can select only 3 different cheese types.");
      button.disabled = true;
      return;
    }

    if (existing && existing.quantity >= 3) {
      alert("You can add maximum 3 quantities per cheese.");
      button.disabled = true;
      return;
    }
  }

  // Sauce rule
  else if (category === "sauce") {
    const sauceTypes = selectedIngredients.filter(item => item.category === "sauce").length;
    if (!existing && sauceTypes >= 3) {
      alert("You can select only 3 sauce types.");
      button.disabled = true;
      return;
    }
    if (existing && existing.quantity >= 3) {
      alert("You can add only 3 units of the same sauce.");
      button.disabled = true;
      return;
    }
  }

  // Topping rule
  else if (category === "topping") {
    const toppingTypes = selectedIngredients.filter(item => item.category === "topping").length;
    if (!existing && toppingTypes >= 4) {
      alert("You can select only 4 topping types.");
      button.disabled = true;
      return;
    }
    if (existing && existing.quantity >= 4) {
      alert("You can add only 4 units of the same topping.");
      button.disabled = true;
      return;
    }
  }

  // Add or increase
  if (existing) {
    existing.quantity += 1;
  } else {
    selectedIngredients.push({ name, price, quantity: 1, category });
  }

  totalPrice += price;
  updateTotal();
  updateCountDisplay(name);
  updateAddButtonStates();
}

function removeIngredient(name, price) {
  const index = selectedIngredients.findIndex(item => item.name === name);
  if (index !== -1) {
    selectedIngredients[index].quantity -= 1;
    totalPrice -= price;

    if (selectedIngredients[index].quantity === 0) {
      selectedIngredients.splice(index, 1);
    }

    updateTotal();
    updateCountDisplay(name);
    updateAddButtonStates();
  }
}

function updateTotal() {
  const totalElement = document.getElementById("totalPrice");
  const listElement = document.getElementById("ingredientList");

  totalElement.textContent = totalPrice;

  if (selectedIngredients.length === 0) {
    listElement.innerHTML = "<em>None</em>";
  } else {
    let listHTML = "<ul>";
    selectedIngredients.forEach(item => {
      listHTML += `<li>${item.name} × ${item.quantity}</li>`;
    });
    listHTML += "</ul>";
    listElement.innerHTML = listHTML;
  }
}

function updateCountDisplay(name) {
  const countSpan = document.getElementById(`count-${name}`);
  const item = selectedIngredients.find(i => i.name === name);
  if (countSpan) {
    countSpan.textContent = item ? item.quantity : 0;
  }
}

function resetSelection() {
  selectedIngredients = [];
  totalPrice = 0;
  updateTotal();
  document.querySelectorAll(".ingredient-counter").forEach(span => span.textContent = 0);
  updateAddButtonStates();
}

function updateAddButtonStates() {
  document.querySelectorAll(".add-btn").forEach(button => {
    const name = button.dataset.name;
    const category = button.dataset.category;
    const existing = selectedIngredients.find(item => item.name === name);

    // BUN logic
    if (category === "bun") {
      const bunItems = selectedIngredients.filter(item => item.category === "bun");
      const bunCount = bunItems.reduce((sum, item) => sum + item.quantity, 0);
      button.disabled = existing?.quantity >= 2 || (!existing && bunCount >= 2);
    }

    // VEG/NONVEG logic
    else if (category === "veg" || category === "nonveg") {
      const vegNonVeg = selectedIngredients.filter(item => item.category === "veg" || item.category === "nonveg");
      const typeCount = vegNonVeg.length;
      button.disabled = existing?.quantity >= 2 || (!existing && typeCount >= 2);
    }

    // Cheese logic
    else if (category === "cheese") {
      const cheeseItems = selectedIngredients.filter(item => item.category === "cheese");
      button.disabled = existing?.quantity >= 3 || (!existing && cheeseItems.length >= 2);
    }

    // Sauce
    else if (category === "sauce") {
      const sauceItems = selectedIngredients.filter(item => item.category === "sauce");
      button.disabled = existing?.quantity >= 2 || (!existing && sauceItems.length >= 2);
    }

    // Topping
    else if (category === "topping") {
      const toppingItems = selectedIngredients.filter(item => item.category === "topping");
      button.disabled = existing?.quantity >= 3 || (!existing && toppingItems.length >= 2);
    }
  });
}

function placeOrder() {
  const name = document.getElementById('custName').value;
  const mobile = document.getElementById('custMobile').value;
  const address = document.getElementById('custAddress').value;
  const paymentMethod = document.querySelector('input[name="payment"]:checked');

  if (!name || !mobile || !address || !paymentMethod) {
    alert("❗Please fill in all the fields and select a payment method.");
    return;
  }

  const selectedMethod = paymentMethod.value;

  if (selectedMethod === "Cash") {
    alert("✅ Order placed successfully with Cash on Delivery!");
    window.location.href = "thankyou.html";
  } else if (selectedMethod === "UPI") {
    document.getElementById("upi-section").style.display = "block";
    document.getElementById("card-section").style.display = "none";
  } else if (selectedMethod === "Card") {
    document.getElementById("card-section").style.display = "block";
    document.getElementById("upi-section").style.display = "none";
  }
}

function confirmCardPayment() {
  alert("✅ Your payment is successful! Order confirmed.");
  window.location.href = "thankyou.html";
}

function confirmUPIPayment() {
  alert("✅ UPI Payment successful! Order confirmed.");
  window.location.href = "thankyou.html";
}

function addToCart() {
  const cartData = {
    ingredients: selectedIngredients,
    total: totalPrice
  };
  localStorage.setItem("brrrgrrrCart", JSON.stringify(cartData));
  alert("🛒 Added to Cart!");
}

function restorePreviousCart() {
  const savedCart = JSON.parse(localStorage.getItem("brrrgrrrCart"));
  if (savedCart && savedCart.ingredients) {
    selectedIngredients = savedCart.ingredients;
    totalPrice = savedCart.total || 0;
    updateTotal();
    selectedIngredients.forEach(item => {
      updateCountDisplay(item.name);
    });
  }
}

window.onload = function () {
  restorePreviousCart();
};
