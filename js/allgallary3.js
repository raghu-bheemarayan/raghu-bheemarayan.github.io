var allImages = [];
var selectedYear = "All";
var selectedLocation = "All";
var activeFilterType = "year"; // "year" or "location"
var slideshowSpeedSec = 3;

function setSlideshowSpeed(sec) {
  slideshowSpeedSec = sec;
  bindFancybox();
}

function bindFancybox() {
  Fancybox.bind("[data-fancybox=\"gallary\"]", {
    Slideshow: {
      timeout: slideshowSpeedSec * 1000
    },
    Toolbar: {
      display: {
        left: ["infobar"],
        middle: [
          "zoomIn",
          "zoomOut",
          "toggle1to1",
          "rotateCCW",
          "rotateCW",
          "flipX",
          "flipY"
        ],
        right: ["slideshow", "fullscreen", "thumbs", "close"]
      }
    }
  });
}

function renderGallery(items) {
  $("#img-container").empty();
  $("#image-count").text(items.length + (items.length === 1 ? " image" : " images"));

  if (!items || items.length === 0) {
    $("#img-container").html("<div class='alert alert-secondary text-center my-4'>No matching images found for the selected option.</div>");
    return;
  }

  var i = 0;
  var cnt = 0;
  var content = "";

  items.forEach(function (item) {
    var path = item.baseFolder + item.filename;
    var tbPath = path.replaceAll("/birds/", "/birds/thmb/")
      .replaceAll("/mammals/", "/mammals/thmb/")
      .replaceAll("/scapes/", "/scapes/thmb/")
      .replaceAll("/blogger/", "/blogger/tb/")
      .replaceAll(".jpg", ".thumbnail.jpg")
      .replaceAll(".png", ".thumbnail.png");

    if (i === 0) {
      // 5px space between rows and columns (gap: 5px)
      content += "<div class='row row-cols-1 row-cols-sm-2 row-cols-md-4 justify-content-center mx-0 mb-0' style='gap: 5px; margin-bottom: 5px !important;'>";
    }

    // 4 images per row: flex: 0 0 calc(25% - 4px) ensures exactly 4 columns with 5px gap
    content += "<div id='cimg_" + item.id + "' class='col px-0 text-center' style='flex: 0 0 calc(25% - 4px); max-width: calc(25% - 4px);'>";
    content += "<div class='position-relative' style='height: 220px;'>";
    content += "<a href='" + path + "' data-fancybox=\"gallary\" data-caption='" + (item.caption || '') + " | " + (item.location || '') + " | " + (item.year || '') + "'>";
    content += "<img class='img-fluid rounded w-100 h-100' style='object-fit: cover;' src='" + tbPath + "' alt='" + (item.caption || '') + "'></a>";
    content += "</div>";
    content += "</div>";

    i++;
    cnt++;
    if (i === 4 || cnt === items.length) {
      content += "</div>";
      i = 0;
      $("#img-container").append(content);
      content = "";
    }
  });

  bindFancybox();
}

function updateValueBadges() {
  var container = $("#value-chips-container");
  container.empty();

  var valuesMap = {};
  allImages.forEach(function (img) {
    var val = (activeFilterType === "year") ? (img.year || "Unknown") : (img.location || "Unknown");
    val = String(val).trim();
    if (!val) val = "Unknown";
    valuesMap[val] = (valuesMap[val] || 0) + 1;
  });

  // Sort values: years descending numerically, locations alphabetically
  var sortedVals = Object.keys(valuesMap).sort(function (a, b) {
    if (activeFilterType === "year") {
      var numA = parseInt(a, 10);
      var numB = parseInt(b, 10);
      if (!isNaN(numA) && !isNaN(numB)) return numB - numA;
    }
    return a.localeCompare(b);
  });

  // Current active value for the selected filter type
  var activeVal = (activeFilterType === "year") ? selectedYear : selectedLocation;

  // Add "All" option button
  var allActive = (activeVal === "All") ? "btn-success active text-white" : "btn-outline-secondary";
  var allBadge = "<button type='button' class='btn btn-sm " + allActive + " value-chip me-1 mb-1' data-val='All'>All <span class='badge bg-dark ms-1'>" + allImages.length + "</span></button>";
  container.append(allBadge);

  sortedVals.forEach(function (val) {
    var isActive = (val === activeVal) ? "btn-success active text-white" : "btn-outline-secondary";
    var chip = "<button type='button' class='btn btn-sm " + isActive + " value-chip me-1 mb-1' data-val='" + val + "'>" + val + " <span class='badge bg-dark ms-1'>" + valuesMap[val] + "</span></button>";
    container.append(chip);
  });
}

function applyFilter() {
  var filtered = allImages.filter(function (img) {
    var matchYear = (selectedYear === "All") || (String(img.year).trim() === selectedYear);
    var matchLocation = (selectedLocation === "All") || (String(img.location).trim() === selectedLocation);
    return matchYear && matchLocation;
  });

  renderGallery(filtered);
}

function initAllGallery() {
  allImages = [];

  if (typeof birds !== "undefined") {
    birds.forEach(function (item) {
      allImages.push(Object.assign({}, item, { category: "Birds", baseFolder: "./images/birds/" }));
    });
  }

  if (typeof mammals !== "undefined") {
    mammals.forEach(function (item) {
      allImages.push(Object.assign({}, item, { category: "Animals", baseFolder: "./images/mammals/" }));
    });
  }

  if (typeof scapes !== "undefined") {
    scapes.forEach(function (item) {
      allImages.push(Object.assign({}, item, { category: "Landscapes", baseFolder: "./images/scapes/" }));
    });
  }

  if (typeof oldSnaps !== "undefined") {
    oldSnaps.forEach(function (item) {
      allImages.push(Object.assign({}, item, { category: "Old Snaps", baseFolder: "./images/blogger/" }));
    });
  }

  allImages = shuffle(allImages);

  // Render initial pills & images
  updateValueBadges();
  applyFilter();

  // Switch between Year and Location mode
  $(".mode-btn").on("click", function () {
    $(".mode-btn").removeClass("active btn-success text-white").addClass("btn-outline-secondary");
    $(this).addClass("active btn-success text-white").removeClass("btn-outline-secondary");

    activeFilterType = $(this).data("mode");
    $("#current-filter-label").text(activeFilterType === "year" ? "Select Year:" : "Select Location:");
    updateValueBadges();
  });

  // Clicking an option chip/badge (No dropdowns)
  $(document).on("click", ".value-chip", function () {
    var val = $(this).data("val");
    if (activeFilterType === "year") {
      selectedYear = String(val);
    } else {
      selectedLocation = String(val);
    }
    updateValueBadges();
    applyFilter();
  });

  // Reset button
  $("#reset-btn").on("click", function () {
    selectedYear = "All";
    selectedLocation = "All";
    activeFilterType = "year";

    $(".mode-btn").removeClass("active btn-success text-white").addClass("btn-outline-secondary");
    $(".mode-btn[data-mode='year']").addClass("active btn-success text-white").removeClass("btn-outline-secondary");
    $("#current-filter-label").text("Select Year:");

    allImages = shuffle(allImages);
    updateValueBadges();
    applyFilter();
  });

  // Slideshow speed button clicks (1s, 2s, 3s, 5s, 10s)
  $(".speed-btn").on("click", function () {
    $(".speed-btn").removeClass("active btn-success text-white").addClass("btn-outline-secondary");
    $(this).addClass("active btn-success text-white").removeClass("btn-outline-secondary");
    var sec = parseInt($(this).data("sec"), 10);
    setSlideshowSpeed(sec);
  });
}
