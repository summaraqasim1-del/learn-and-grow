// Learn & Grow Academy — self-marking multiple-choice quiz
(function () {
  const data = JSON.parse(document.getElementById("quiz-data").textContent);
  const list = document.getElementById("questions");
  const total = data.questions.length;
  let answered = 0, correct = 0;
  const L = ["A", "B", "C", "D"];

  function update() {
    document.getElementById("score").textContent = "Score: " + correct + " / " + answered + " answered (" + total + " questions)";
    document.querySelector(".bar i").style.width = (answered / total * 100) + "%";
    if (answered === total) {
      const pct = Math.round(correct / total * 100);
      const r = document.getElementById("result");
      r.style.display = "block";
      r.querySelector("h2").textContent = "You scored " + correct + " out of " + total + " (" + pct + "%)";
      r.querySelector("p").textContent = pct >= 80 ? "Excellent work! You know this chapter well." :
        pct >= 50 ? "Good effort. Look again at the questions you got wrong, then try the full paper." :
        "Keep going. Revise this chapter's topics, then try the quiz again.";
      r.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  data.questions.forEach((q, i) => {
    const box = document.createElement("div");
    box.className = "q";
    box.innerHTML = '<div class="n">Question ' + (i + 1) + (q.topic ? " · Topic " + q.topic : "") + '</div><div class="stem">' + q.stem + '</div>';
    const fb = document.createElement("div");
    fb.className = "fb";
    q.options.forEach((o, j) => {
      const b = document.createElement("button");
      b.className = "opt";
      b.type = "button";
      b.innerHTML = "<b>" + L[j] + "</b><span>" + o + "</span>";
      b.addEventListener("click", () => {
        const btns = box.querySelectorAll(".opt");
        btns.forEach(x => x.disabled = true);
        btns[q.answer].classList.add("right");
        answered++;
        if (j === q.answer) { correct++; fb.className = "fb ok"; fb.textContent = "Correct!"; }
        else { b.classList.add("wrong"); fb.className = "fb no"; fb.textContent = "Not quite — the correct answer is " + L[q.answer] + "."; }
        update();
      });
      box.appendChild(b);
    });
    box.appendChild(fb);
    list.appendChild(box);
  });
  document.getElementById("restart").addEventListener("click", () => location.reload());
  update();
})();
