(() => {
	const root = document.documentElement;
	root.classList.add("js");
	const requested = new URLSearchParams(location.search).get("theme");
	let saved = null;
	try {
		saved = localStorage.getItem("theme");
	} catch (error) {}
	const initial = requested || saved;
	if (initial === "light" || initial === "dark") root.dataset.theme = initial;

	const current = () => root.dataset.theme
		|| (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");

	document.addEventListener("DOMContentLoaded", () => {
		document.querySelector(".theme")?.addEventListener("click", () => {
			const next = current() === "dark" ? "light" : "dark";
			root.dataset.theme = next;
			try {
				localStorage.setItem("theme", next);
			} catch (error) {}
		});
	});
})();
