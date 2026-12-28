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

const de = document.documentElement.lang === "de";
for (const viewer of document.querySelectorAll(".viewer")) {
  const switches = viewer.querySelector(".switches");
  switches.hidden = false;
  switches.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button) return;
    for (const option of switches.children)
      option.setAttribute("aria-pressed", String(option === button));
    viewer.querySelector("img").src = "../scout.svg#" + button.dataset.layer;
    viewer.querySelector("p").textContent = button.dataset.caption;
  });
}
for (const block of document.querySelectorAll("pre")) {
  if (!navigator.clipboard) break;
  const copy = document.createElement("button");
  copy.className = "copy";
  const label = de ? "Code kopieren" : "Copy code";
  copy.textContent = label;
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(block.textContent);
      copy.textContent = de ? "Kopiert" : "Copied";
    } catch {
      copy.textContent = de ? "Bitte manuell kopieren" : "Copy manually";
    }
    setTimeout(() => { copy.textContent = label; }, 2000);
  };
  block.after(copy);
}
document.addEventListener("keydown", event => {
  if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey && event.target !== box) {
    event.preventDefault();
    box.focus();
  }
});
document.addEventListener("click", event => {
  if (!event.target.closest("header")) list.hidden = true;
});
const progress = document.querySelector(".progress");
const up = document.createElement("a");
up.href = "#top";
up.textContent = "↑";
up.className = "up";
up.setAttribute("aria-label", de ? "Nach oben" : "Back to top");
document.body.append(up);
function position() {
  const extent = document.documentElement.scrollHeight - innerHeight;
  progress.style.transform = "scaleX(" + (extent > 0 ? scrollY / extent : 0) + ")";
  up.hidden = scrollY < 550;
}
window.addEventListener("scroll", position, {passive:true});
position();
