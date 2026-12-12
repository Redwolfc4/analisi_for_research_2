Figure 6 of the manuscript: Sushi AI screen for photograph 0344 (E11-B).
`capture_app_screenshot.cjs` uploads golden_plate_0344.jpg to the running app (frontend :3002, backend :8008), translates
the Indonesian interface labels into English in the browser (the application code is not changed), hides cards that are
not in the figure, and captures the left panel (arg `1440 left`) and the right panel (arg `2100 right`) at 3x scale.
The two clips are placed side by side and resized to 2600 px wide. Playwright needs a browser path; adjust `executablePath`.
