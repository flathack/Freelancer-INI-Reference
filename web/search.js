// Search box: every word has to occur in the name, the place or the summary; hits in the name come first.
const box = document.getElementById("search"), list = document.getElementById("results");
let rows;
async function search() {
  const words = box.value.toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) { list.hidden = true; return; }
  rows ??= fetch("search.json").then(answer => answer.json());
  const found = [];
  for (const row of await rows) {
    const name = row[1].toLowerCase(), all = (name + " " + row[2] + " " + row[3]).toLowerCase();
    if (words.every(word => all.includes(word)))
      found.push([name === words.join(" ") ? 0 : name.startsWith(words[0]) ? 1 : words.some(word => name.includes(word)) ? 2 : 3, row]);
  }
  found.sort((a, b) => a[0] - b[0]);
  list.replaceChildren(...found.slice(0, 60).map(([, [link, name, where, summary]]) => {
    const item = document.createElement("li"), target = document.createElement("a"), place = document.createElement("small");
    target.href = link; target.textContent = name; place.textContent = where + " – " + summary;
    item.append(target, place);
    return item;
  }));
  if (!found.length) list.textContent = box.dataset.none;
  list.hidden = false;
}
box.addEventListener("input", search);
box.addEventListener("keydown", event => {
  if (event.key === "Enter") list.querySelector("a")?.click();
  if (event.key === "Escape") { box.value = ""; list.hidden = true; }
});
list.addEventListener("click", event => { if (event.target.tagName === "A") list.hidden = true; });
