// Served late on purpose by the demo server. Until this runs, clicks on
// #subscribe do nothing at all, and no error is shown.
document.getElementById("subscribe").addEventListener("click", function () {
  document.getElementById("result").textContent = "Subscribed";
});
// The app tells the outside world it is ready. Tests can wait for this.
document.body.dataset.ready = "true";
