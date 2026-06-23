# Favorites Extraction

The PhotoDay API download gives the whole gallery. Favorites are different: they are tied to the browser/account state used on the PhotoDay site.

For `IHSGRAD26`, the page showed:

```text
Favorites (161)
```

After the Favorites filter was selected, the browser DOM contained thumbnail images whose `alt` attributes were the original filenames. Collecting those filenames was enough to copy the corresponding full downloaded JPGs from `IHSGRAD26/`.

## Browser-side filename collection snippet

Run this from a browser automation context on the PhotoDay gallery page after the Favorites filter is active:

```js
const favoriteNames = new Set();

for (let step = 0; step < 80; step++) {
  const imgs = Array.from(document.querySelectorAll('img[alt]'))
    .map((img) => img.alt)
    .filter((alt) => /\\.jpe?g$/i.test(alt));

  for (const name of imgs) favoriteNames.add(name);
  if (favoriteNames.size >= 161) break;

  window.scrollBy(0, 650);
  await new Promise((resolve) => setTimeout(resolve, 450));
}

console.log(JSON.stringify([...favoriteNames].sort(), null, 2));
```

Save the result as a JSON array, for example:

```text
favorites/IHSGRAD26-favorites-names.json
```

Then copy the matching originals:

```sh
python3 scripts/copy_favorites.py IHSGRAD26 favorites/IHSGRAD26-favorites-names.json
```

