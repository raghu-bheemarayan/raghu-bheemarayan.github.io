var slideshowSpeedSec = 3;
var activeField = "all";
var currentFilteredMammals = [];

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
  $("#animal-count").text(items.length + (items.length === 1 ? " image" : " images"));

  if (!items || items.length === 0) {
    $("#img-container").html("<div class='alert alert-secondary text-center my-4'>No matching animal photos found. Try another search term.</div>");
    return;
  }

  var i = 0;
  var cnt = 0;
  var content = "";

  items.forEach(function (mammal) {
    var path = "./images/mammals/" + mammal.filename;
    var tbPath = path.replaceAll("/mammals/", "/mammals/thmb/").replaceAll(".jpg", ".thumbnail.jpg").replaceAll(".png", ".thumbnail.png");

    if (i === 0) {
      // 5px space between rows and columns (gap: 5px)
      content += "<div class='row row-cols-1 row-cols-sm-2 row-cols-md-4 justify-content-center mx-0 mb-0' style='gap: 5px; margin-bottom: 5px !important;'>";
    }

    // 4 images per row: flex: 0 0 calc(25% - 4px) ensures exactly 4 columns with 5px gap
    content += "<div id='cimg_" + mammal.id + "' class='col px-0 text-center' style='flex: 0 0 calc(25% - 4px); max-width: calc(25% - 4px);'>";
    content += "<div class='position-relative' style='height: 220px;'>";
    content += "<a href='" + path + "' data-fancybox=\"gallary\" data-caption='" + (mammal.caption || '') + " | " + (mammal.location || '') + " | " + (mammal.year || '') + "'>";
    content += "<img class='img-fluid rounded w-100 h-100' style='object-fit: cover;' src='" + tbPath + "' alt='" + (mammal.caption || '') + "'></a>";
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

function applyFilter() {
  var query = ($("#filter-search").val() || "").trim().toLowerCase();

  if (!query) {
    currentFilteredMammals = mammals.slice();
  } else {
    currentFilteredMammals = mammals.filter(function (mammal) {
      var caption = (mammal.caption || "").toLowerCase();
      var location = (mammal.location || "").toLowerCase();
      var year = (mammal.year || "").toString().toLowerCase();

      if (activeField === "caption") {
        return caption.includes(query);
      } else if (activeField === "location") {
        return location.includes(query);
      } else if (activeField === "year") {
        return year.includes(query);
      } else {
        return caption.includes(query) || location.includes(query) || year.includes(query);
      }
    });
  }

  renderGallery(currentFilteredMammals);
}

function initMammalsGallery() {
  currentFilteredMammals = shuffle(mammals);
  renderGallery(currentFilteredMammals);

  // Instant filter on typing
  $("#filter-search").on("input", function () {
    applyFilter();
  });

  // Clear search button
  $("#clear-search-btn").on("click", function () {
    $("#filter-search").val("").focus();
    applyFilter();
  });

  // Filter target group button clicks (All, Name, Location, Year)
  $(".field-btn").on("click", function () {
    $(".field-btn").removeClass("active btn-success").addClass("btn-outline-secondary");
    $(this).addClass("active btn-success").removeClass("btn-outline-secondary");
    activeField = $(this).data("field");
    applyFilter();
  });

  // Reset button
  $("#reset-all-btn").on("click", function () {
    $("#filter-search").val("");
    activeField = "all";
    $(".field-btn").removeClass("active btn-success").addClass("btn-outline-secondary");
    $(".field-btn[data-field='all']").addClass("active btn-success").removeClass("btn-outline-secondary");
    currentFilteredMammals = shuffle(mammals);
    renderGallery(currentFilteredMammals);
  });

  // Slideshow speed button clicks (1s, 2s, 3s, 5s, 10s)
  $(".speed-btn").on("click", function () {
    $(".speed-btn").removeClass("active btn-success text-white").addClass("btn-outline-secondary");
    $(this).addClass("active btn-success text-white").removeClass("btn-outline-secondary");
    var sec = parseInt($(this).data("sec"), 10);
    setSlideshowSpeed(sec);
  });
}
