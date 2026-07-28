const field = document.getElementById("field");
const result = document.getElementById("result");
let timer;

field.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(() => search(field.value), 300);
});

async function search(q) {
    if (q.trim() === "") {
        result.innerHTML = "";
        return;
    }

    const answer = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
    const data = await answer.json();

    result.innerHTML = data.result
    .map(s => `<li><a href="/info/${s.id}/${s.route}">${s.review}</a></li>`)
    .join("");

}
