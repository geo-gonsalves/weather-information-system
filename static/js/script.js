/**
 * Weather Information Website — Frontend JavaScript
 * Handles loading indicators, empty-search validation, clear button,
 * and smooth scrolling for the hourly forecast strip.
 */

document.addEventListener("DOMContentLoaded", () => {
  const loadingOverlay = document.getElementById("loading-overlay");
  const clientError = document.getElementById("client-error");
  const clientErrorText = document.getElementById("client-error-text");

  function showLoading() {
    if (!loadingOverlay) return;
    loadingOverlay.hidden = false;
    loadingOverlay.setAttribute("aria-hidden", "false");
  }

  function hideLoading() {
    if (!loadingOverlay) return;
    loadingOverlay.hidden = true;
    loadingOverlay.setAttribute("aria-hidden", "true");
  }

  function showClientError(message) {
    if (!clientError || !clientErrorText) return;
    clientErrorText.textContent = message;
    clientError.hidden = false;
  }

  function hideClientError() {
    if (!clientError) return;
    clientError.hidden = true;
  }

  // Ensure overlay is never stuck when navigating back via browser history (bfcache)
  window.addEventListener("pageshow", () => {
    hideLoading();
    document.querySelectorAll(".search-btn").forEach((btn) => {
      btn.disabled = false;
    });
  });

  // Attach validation, clear button, and loading state to every search form
  document.querySelectorAll(".js-search-form").forEach((form) => {
    const input = form.querySelector(".search-input");
    const clearBtn = form.querySelector(".clear-btn");
    const submitBtn = form.querySelector(".search-btn");

    if (!input) return;

    const syncClearButton = () => {
      if (clearBtn) {
        clearBtn.hidden = input.value.length === 0;
      }
    };

    syncClearButton();
    input.addEventListener("input", () => {
      syncClearButton();
      if (input.value.trim()) {
        hideClientError();
      }
    });

    if (clearBtn) {
      clearBtn.addEventListener("click", () => {
        input.value = "";
        syncClearButton();
        input.focus();
      });
    }

    form.addEventListener("submit", (event) => {
      const cleanedCity = input.value.trim();
      if (!cleanedCity) {
        event.preventDefault();
        showClientError("Please enter a city name before searching.");
        input.focus();
        return;
      }

      input.value = cleanedCity;
      hideClientError();
      if (submitBtn) {
        submitBtn.disabled = true;
      }
      showLoading();
    });
  });

  // Show loading indicator when clicking quick-search city chips
  document.querySelectorAll(".js-city-link").forEach((link) => {
    link.addEventListener("click", () => {
      hideClientError();
      showLoading();
    });
  });

  // Smooth scroll controls for the 24-hour forecast strip
  const hourlyStrip = document.getElementById("hourly-strip");
  const prevBtn = document.getElementById("hourly-prev");
  const nextBtn = document.getElementById("hourly-next");

  if (hourlyStrip && prevBtn && nextBtn) {
    const scrollStep = 340;

    const updateScrollButtons = () => {
      const maxScrollLeft = hourlyStrip.scrollWidth - hourlyStrip.clientWidth;
      prevBtn.disabled = hourlyStrip.scrollLeft <= 4;
      nextBtn.disabled = hourlyStrip.scrollLeft >= maxScrollLeft - 4;
    };

    prevBtn.addEventListener("click", () => {
      hourlyStrip.scrollBy({ left: -scrollStep, behavior: "smooth" });
    });

    nextBtn.addEventListener("click", () => {
      hourlyStrip.scrollBy({ left: scrollStep, behavior: "smooth" });
    });

    hourlyStrip.addEventListener("scroll", updateScrollButtons, { passive: true });
    window.addEventListener("resize", updateScrollButtons);
    updateScrollButtons();
  }
});
