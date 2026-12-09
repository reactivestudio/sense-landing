(() => {
	const root = document.documentElement;
	const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

	const indexChildren = (selector) => document
		.querySelectorAll(selector)
		.forEach((parent) => [...parent.children].forEach((child, index) => child.style.setProperty("--i", index)));

	indexChildren(".hero-copy");
	indexChildren(".funnel");
	indexChildren(".run ol");
	indexChildren(".code code");
	indexChildren(".dora");
	indexChildren(".art-funnel");
	indexChildren(".art-steps");
	indexChildren(".art-bars");
	indexChildren(".flow");
	indexChildren(".giant-stats");
	indexChildren(".wait");
	indexChildren(".load");
	indexChildren(".stages");
	indexChildren(".minutes");
	indexChildren(".runs");
	[".cells", ".roles", ".ticks", ".io", ".features", ".stations", ".pm-step", ".pm-service"].forEach(indexChildren);
	document
		.querySelectorAll(".matrix, .path-map svg, .hub svg, .sources-map svg")
		.forEach((figure) => figure
			.querySelectorAll(".mx-row, .pm-step, .pm-service, .hub-node, .src-node")
			.forEach((element, index) => element.style.setProperty("--i", index)));
	document
		.querySelectorAll(".giant-stats > div")
		.forEach((tile, index) => tile.querySelector("path")?.style.setProperty("--i", index));

	document.querySelectorAll("[data-letters]").forEach((title) => {
		title.setAttribute("aria-label", title.textContent);
		let index = 0;
		title.innerHTML = title.textContent
			.trim()
			.split(/\s+/)
			.map((word) => `<span class="word" aria-hidden="true">${[...word]
				.map((letter) => `<span class="ch" style="--i: ${index++}">${letter}</span>`)
				.join("")}</span>`)
			.join(" ");
	});
	indexChildren(".assemble .rail");

	const statements = [...document.querySelectorAll("[data-words]")];
	statements.forEach((statement) => {
		const words = statement.textContent.trim().split(/\s+/);
		const keyStart = words.indexOf("builds") + 1;
		statement.innerHTML = words
			.map((word, index) => `<span class="w${keyStart > 0 && index >= keyStart && index < keyStart + 2 ? " key" : ""}">${word}</span>`)
			.join(" ");
	});
	document
		.querySelectorAll(".dora > div")
		.forEach((tile, index) => tile.querySelector("path")?.style.setProperty("--i", index));
	document
		.querySelectorAll(".funnel .bar-mask i")
		.forEach((bar, index) => bar.style.setProperty("--i", 3 - index));

	const animated = document.querySelectorAll("[data-reveal], [data-chart], .card-art");
	if (reduced || !("IntersectionObserver" in window)) {
		animated.forEach((element) => element.classList.add("in"));
	} else {
		const observer = new IntersectionObserver((entries) => entries
			.filter((entry) => entry.isIntersecting)
			.forEach((entry) => {
				entry.target.classList.add("in");
				observer.unobserve(entry.target);
			}), { rootMargin: "0px 0px -15% 0px" });
		animated.forEach((element) => observer.observe(element));
	}

	const nav = document.querySelector("[data-nav]");
	const trigger = document.querySelector("[data-menu-trigger]");
	const burger = document.querySelector("[data-burger]");
	const menu = document.querySelector("[data-menu]");
	let closeTimer;

	const setMenu = (open) => {
		clearTimeout(closeTimer);
		nav.classList.toggle("open", open);
		trigger.setAttribute("aria-expanded", open);
		burger.setAttribute("aria-expanded", open);
	};

	const closeLater = () => {
		clearTimeout(closeTimer);
		closeTimer = setTimeout(() => setMenu(false), 400);
	};

	const hoverable = matchMedia("(hover: hover) and (min-width: 1001px)");
	trigger.addEventListener("mouseenter", () => hoverable.matches && setMenu(true));
	trigger.addEventListener("mouseleave", () => hoverable.matches && closeLater());
	menu.addEventListener("mouseenter", () => hoverable.matches && clearTimeout(closeTimer));
	menu.addEventListener("mouseleave", () => hoverable.matches && closeLater());
	trigger.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
	burger.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
	menu.addEventListener("click", (event) => event.target.closest("a") && setTimeout(() => setMenu(false), 150));
	document.addEventListener("keydown", (event) => event.key === "Escape" && setMenu(false));

	document.querySelectorAll("[data-rail]").forEach((rail) => {
		const block = rail.parentElement;
		const dots = [...block.querySelectorAll("[data-rail-dots] i")];
		const cards = [...rail.children];
		const step = () => cards[1].offsetLeft - cards[0].offsetLeft;
		block.querySelector("[data-rail-prev]").addEventListener("click", () => rail.scrollBy({ left: -step(), behavior: "smooth" }));
		block.querySelector("[data-rail-next]").addEventListener("click", () => rail.scrollBy({ left: step(), behavior: "smooth" }));
		rail.addEventListener("scroll", () => {
			const active = Math.round(rail.scrollLeft / step());
			dots.forEach((dot, index) => dot.classList.toggle("on", index === Math.min(active, dots.length - 1)));
		}, { passive: true });
	});

	const countUp = (element) => {
		const text = element.textContent;
		const target = parseFloat(text);
		const decimals = (text.split(".")[1] ?? "").replace(/\D/g, "").length;
		const suffix = text.replace(/[\d.]/g, "");
		const started = performance.now();
		const tick = (now) => {
			const progress = Math.min(1, (now - started) / 1400);
			const eased = 1 - (1 - progress) ** 3;
			element.textContent = `${(target * eased).toFixed(decimals)}${suffix}`;

			if (progress < 1) requestAnimationFrame(tick);
		};
		requestAnimationFrame(tick);
	};

	if (!reduced && "IntersectionObserver" in window) {
		const counters = new IntersectionObserver((entries) => entries
			.filter((entry) => entry.isIntersecting)
			.forEach((entry) => {
				entry.target.querySelectorAll("b").forEach(countUp);
				counters.unobserve(entry.target);
			}), { rootMargin: "0px 0px -20% 0px" });
		document.querySelectorAll(".giant-stats").forEach((stats) => counters.observe(stats));
	}

	document
		.querySelectorAll(".graph-scroll, .drift")
		.forEach((scroller) => {
			scroller.scrollLeft = (scroller.scrollWidth - scroller.clientWidth) / 2;
		});

	const stories = [...document.querySelectorAll("[data-story]")];

	const hero = document.querySelector("[data-hero]");
	const scrolled = [...document.querySelectorAll("[data-scroll]")].map((element) => ({ element, top: 0 }));
	const measure = () => scrolled.forEach((entry) => {
		let top = 0;
		for (let node = entry.element; node; node = node.offsetParent) top += node.offsetTop;
		entry.top = top;
	});
	const pins = [...document.querySelectorAll("[data-pin]")];
	const horizontalRail = document.querySelector(".hrail");
	const tilts = [...document.querySelectorAll("[data-tilt]")];
	const darkScenes = [...document.querySelectorAll(".scene-black")];
	const scene = document.querySelector("[data-scene]");
	const sceneParts = [...scene.querySelectorAll("[data-step], .s-node, .s-link")];
	const chapters = document.querySelector("[data-chapters]");
	const chapterLines = [...chapters.querySelectorAll(".chapter")];
	const chapterSections = chapterLines.map((line) => document.querySelector(line.querySelector(".chapter-line").getAttribute("href")));
	const subLinks = [...chapters.querySelectorAll("[data-sub]")];
	const subTargets = subLinks.map((link) => document.querySelector(link.getAttribute("href")));
	const how = document.querySelector("#how");
	const stacked = matchMedia("(max-width: 1000px)");

	const clamp = (value) => Math.min(1, Math.max(0, value));

	const lightScene = (active) => sceneParts.forEach((part) => {
		const index = Number(part.dataset.step ?? part.dataset.i);
		part.classList.toggle("on", index <= active);
	});

	const pinProgress = (element, height) => {
		const box = element.getBoundingClientRect();

		return clamp(-box.top / (box.height - height));
	};

	const update = () => {
		const height = innerHeight;
		hero.style.setProperty("--h", reduced || stacked.matches ? 0 : pinProgress(hero, height).toFixed(3));
		scrolled.forEach(({ element, top }) => element.style.setProperty("--s", reduced ? 1 : clamp((height - top + scrollY) / (height * 0.8)).toFixed(3)));
		pins.forEach((pin) => pin.style.setProperty("--pin", reduced ? 1 : pinProgress(pin, height).toFixed(3)));
		horizontalRail.style.setProperty("--travel", `${Math.max(0, horizontalRail.scrollWidth - horizontalRail.clientWidth)}px`);
		tilts.forEach((tilt) => {
			const top = tilt.getBoundingClientRect().top;
			tilt.style.setProperty("--p", reduced ? 1 : clamp((height - top) / (height * 0.7)).toFixed(3));
		});

		stories.forEach((story) => {
			const count = Number(story.dataset.story);
			const box = story.getBoundingClientRect();
			const progress = clamp(-box.top / (box.height - height));
			const stage = String(Math.min(count - 1, Math.floor(progress * count)));

			story.style.setProperty("--progress", progress.toFixed(3));

			if (story.dataset.stage === stage) return;
			story.dataset.stage = stage;
			story.querySelectorAll("[data-upto]").forEach((element) => element.classList.toggle("on", Number(element.dataset.upto) <= Number(stage)));
			story.querySelectorAll("[data-at]").forEach((element) => element.classList.toggle("on", element.dataset.at === stage));
			story.querySelectorAll("[data-story-count]").forEach((element) => {
				element.textContent = Number(stage) + 1;
			});
			const values = story.dataset.values?.split(",");
			story.querySelectorAll("[data-story-value]").forEach((element) => {
				element.textContent = values?.[stage] ?? "";
			});
		});

		statements.forEach((statement) => {
			const pinned = statement.closest("[data-words-scene]");
			const box = statement.getBoundingClientRect();
			const words = statement.children;
			const progress = pinned
				? clamp(pinProgress(pinned, height) * 1.25)
				: clamp((height * 0.8 - box.top) / (box.height + height * 0.3));
			const lit = reduced ? words.length : Math.round(progress * words.length);
			[...words].forEach((word, index) => word.classList.toggle("lit", index < lit));
		});

		nav.classList.toggle("on-dark", darkScenes.some((sceneBlock) => {
			const box = sceneBlock.getBoundingClientRect();

			return box.top <= 52 && box.bottom >= 26;
		}));

		if (stacked.matches || reduced) {
			lightScene(3);
		} else {
			const box = scene.getBoundingClientRect();
			const progress = clamp(-box.top / (box.height - height));
			lightScene(Math.min(3, Math.floor(progress * 4.2)));
		}

		nav.classList.toggle("stuck", scrollY > 8);
		const current = chapterSections.findLastIndex((section) => section.getBoundingClientRect().top < height * 0.5);
		const beforeScene = how.getBoundingClientRect().top > height * 0.5;
		chapters.classList.toggle("show", current >= 0 && beforeScene);
		chapterLines.forEach((line, index) => line.classList.toggle("on", index === current));
		const currentSub = subTargets.findLastIndex((target) => target.getBoundingClientRect().top < height * 0.5);
		subLinks.forEach((link, index) => link.classList.toggle("on", index === currentSub));
	};

	let queued = false;
	const schedule = () => {
		if (queued) return;
		queued = true;
		requestAnimationFrame(() => {
			queued = false;
			update();
		});
	};

	const remeasure = () => {
		measure();
		schedule();
	};

	addEventListener("scroll", schedule, { passive: true });
	addEventListener("resize", remeasure);
	addEventListener("load", remeasure);
	document.fonts?.ready.then(remeasure);
	measure();
	update();
})();

(() => {
	document.querySelectorAll(".asx-open [data-letters]").forEach((title) => {
		const letters = [...title.querySelectorAll(".ch")];
		const words = [];
		letters.forEach((letter) => {
			const previous = letter.previousSibling;
			const startsWord = !previous || previous.nodeType === Node.TEXT_NODE;
			if (startsWord) words.push([]);
			words.at(-1).push(letter);
		});
		words.forEach((word) => {
			const wrapper = document.createElement("span");
			wrapper.className = "asx-word";
			word[0].before(wrapper);
			wrapper.append(...word);
		});
	});

	const numbers = [...document.querySelectorAll("[data-asx-count]")];
	const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

	if (reduced || !("IntersectionObserver" in window)) return;

	const countUp = (element) => {
		const target = parseFloat(element.textContent);
		const decimals = (element.textContent.split(".")[1] ?? "").length;
		const started = performance.now();
		const tick = (now) => {
			const progress = Math.min(1, (now - started) / 1600);
			element.textContent = (target * (1 - (1 - progress) ** 4)).toFixed(decimals);

			if (progress < 1) requestAnimationFrame(tick);
		};
		requestAnimationFrame(tick);
	};

	const observer = new IntersectionObserver((entries) => entries
		.filter((entry) => entry.isIntersecting)
		.forEach((entry) => {
			countUp(entry.target);
			observer.unobserve(entry.target);
		}), { rootMargin: "0px 0px -25% 0px" });
	numbers.forEach((number) => observer.observe(number));
})();
