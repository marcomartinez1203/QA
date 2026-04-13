/**
 * sample_script.js - Código JavaScript con problemas intencionales
 * Para demostrar las capacidades de PyQuality con JavaScript.
 *
 * Problemas incluidos:
 * - console.log olvidados
 * - Uso de var en lugar de let/const
 * - Igualdad débil (== en lugar de ===)
 * - eval() peligroso
 * - innerHTML sin sanitizar
 * - TODO pendientes
 */

// === PROBLEMA: var en lugar de const/let ===
var userName = "Carlos";
var userAge = 25;
var API_URL = "https://api.example.com";

// === PROBLEMA: console.log de debugging ===
console.log("Iniciando aplicación...");
console.log("Usuario:", userName);

// === PROBLEMA: Igualdad débil ===
function checkUserType(user) {
    // Esto puede producir errores sutiles
    if (user.age == "18") {  // == vs ===
        console.log("Es mayor de edad");
        return "adult";
    }

    // TODO: Agregar validación de admin users
    if (user.role == 1) {  // == vs ===
        return "admin";
    }

    return "regular";
}

// === PROBLEMA: eval() peligroso ===
function executeUserCommand(userInput) {
    // VULNERABILIDAD CRÍTICA: Nunca hagas esto
    var result = eval(userInput);
    console.log("Resultado:", result);
    return result;
}

// === PROBLEMA: innerHTML sin sanitizar (XSS) ===
function renderUserProfile(userData) {
    var container = document.getElementById("profile");
    // VULNERABILIDAD: userData podría contener HTML malicioso
    container.innerHTML = "<h2>" + userData.name + "</h2><p>" + userData.bio + "</p>";

    console.debug("Profile rendered for:", userData.name);
}

// === PROBLEMA: alert() bloqueante ===
function showWelcome(name) {
    // FIXME: Reemplazar con modal custom
    alert("¡Bienvenido, " + name + "!");
    console.warn("Alert mostrado");
}

// HACK: Solución temporal, refactorizar urgente
function calculateTotal(items) {
    var total = 0;
    for (var i = 0; i < items.length; i++) {
        // TODO: Considerar descuentos
        total = total + items[i].price;
    }
    console.log("Total calculado:", total);
    return total;
}

// XXX: Este código es experimental, no usar en producción
function saveToLocalStorage(key, data) {
    var serialized = JSON.stringify(data);
    localStorage.setItem(key, serialized);
    console.log("Guardado:", key);
}
