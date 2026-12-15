// Smooth open/close for .accordion-group. Without this script the
// native <details> element still opens and closes, just without animation.
(function () {
  const exclusive = false; // only one panel open at a time
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  document.querySelectorAll('.accordion-group').forEach(function (group) {
    const items = group.querySelectorAll('.acc-item');

    function animate(wrapper, from, to, done) {
      if (reduceMotion) { done(); return; }
      wrapper.style.height = from + 'px';
      wrapper.offsetHeight; // apply the start height before animating
      wrapper.style.height = to + 'px';
      wrapper.addEventListener('transitionend', function end(e) {
        if (e.propertyName !== 'height') return;
        wrapper.removeEventListener('transitionend', end);
        done();
      });
    }

    function open(item) {
      const wrapper = item.querySelector('.content-wrapper');
      item.open = true;
      item.classList.add('is-open');
      animate(wrapper, 0, wrapper.scrollHeight, function () {
        if (item.classList.contains('is-open')) wrapper.style.height = '';
      });
    }

    function close(item) {
      const wrapper = item.querySelector('.content-wrapper');
      item.classList.remove('is-open');
      animate(wrapper, wrapper.offsetHeight, 0, function () {
        if (!item.classList.contains('is-open')) {
          item.open = false;
          wrapper.style.height = '';
        }
      });
    }

    items.forEach(function (item) {
      item.querySelector('summary').addEventListener('click', function (e) {
        e.preventDefault();
        if (item.classList.contains('is-open')) {
          close(item);
          return;
        }
        if (exclusive) {
          items.forEach(function (other) {
            if (other !== item && other.classList.contains('is-open')) close(other);
          });
        }
        open(item);
      });
    });
  });
})();

let deplier_toggle = false;
function plier_deplier() {
  deplier_toggle = !deplier_toggle;

  document.querySelectorAll(".acc-item").forEach((accordion) => {
    if (deplier_toggle) {
      accordion.classList.add("is-open");
      accordion.setAttribute("open", "");
    }
    else {
      accordion.classList.remove("is-open");
      accordion.removeAttribute("open");
    }
  });
}