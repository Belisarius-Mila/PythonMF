"use strict";

// Jména jsou jen v části odkazu za #. Bez ní fungují všechny tři odkazy také.
function showNames() {
  const title = document.getElementById("names");
  const row = title.parentElement;
  title.textContent = "";
  row.hidden = true;
  if (location.hash.length > 240) return;
  let names;
  try {
    names = decodeURIComponent(location.hash.slice(1)).normalize("NFC").split("-");
  } catch {
    return;
  }
  if (names.length !== 3 || !names.every(name => /^\p{L}{1,12}$/u.test(name))) return;
  title.textContent = names[0] + ", " + names[1] + " a " + names[2];
  row.hidden = false;
}

showNames();
window.addEventListener("hashchange", showNames);
