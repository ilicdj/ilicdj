# When the wall cannot be shown

| | Seen when | Made of |
| --- | --- | --- |
| **The unfinished corner** | a page does not exist | `app/error.vue`, status 404 |
| Plain words | any other error, status kept | `app/error.vue` |
| **The lamp is out** | the site cannot be reached | `offline.html`, shown by `sw.js` |

## Where things live

| File | Job |
| --- | --- |
| `app/content/interruptions.ts` | **All words of these pages** |
| `app/assets/css/interruption.css` | Their layout, shared by both |
| `app/assets/stills/` | The two stills and the bare plaster behind them |
| `modules/offline/` | Builds `offline.html` and `sw.js`, and registers the worker. Production builds only |
| `modules/static-404/` | `nuxt generate` only: makes `404.html` the finished page instead of an empty shell |
| `app/plugins/error-details.server.ts` | Messages of server errors go to the server log, not into the page |
| `sculpt/stills/scripts/` | Makes the stills |

`offline.html` (108 kB) carries its styles, both fonts and its pictures inside it. The worker keeps this one file and nothing else.
Its cache is named after a fingerprint of the page, so a changed page reaches visitors without raising a number anywhere.

## Make the stills again

```
blender -b --factory-startup -P sculpt/stills/scripts/corner.py   -- <project>/sculpt/fresco/build/stills/corner.png 140 112
blender -b --factory-startup -P sculpt/stills/scripts/lamp_out.py -- <project>/sculpt/fresco/build/stills/lamp.png 140 128
blender -b --factory-startup -P sculpt/stills/scripts/bare.py     -- corner <project>/sculpt/fresco/build/stills/corner-bare.png
blender -b --factory-startup -P sculpt/stills/scripts/bare.py     -- lamp <project>/sculpt/fresco/build/stills/lamp-bare.png
node sculpt/stills/scripts/web.mjs
```

Paths to pictures have to be absolute. `near` at the end of the first two lines renders the bird close up.
They read `fresco_trowel.png` and `fresco_grain.png` from `sculpt/fresco/build/tex`, see `app/wall/README.md`.

## Deployment

The project names no host, so this is what any host has to do.

- **HTTPS**, or browsers refuse the worker. `localhost` is the exception.
- **No rule that answers every address with the home page or with `200.html`.** Missing pages would get status 200.
- `sw.js` has to lie at the root of the site (or of its base path) and must not be cached for long.
- **With a server** (`npm run build`): nothing else. The application sends the status itself.
- **Static files** (`npm run generate`, upload `.output/public`): addresses without a file have to get `404.html` with status 404.
  GitHub Pages, Cloudflare Pages, Netlify and Vercel do so by themselves. Otherwise:

  ```
  # nginx
  error_page 404 /404.html;
  location / { try_files $uri $uri/index.html =404; }

  # Apache
  ErrorDocument 404 /404.html
  ```
- There is no content security policy now. A later one has to allow inline styles, the inline script and `data:` pictures and fonts for
  `offline.html`; the worker passes the header of that file on.

## Try it

Stop the development server first, both use `.nuxt`. Take a port nothing else uses: the worker belongs to the whole address,
port included.

```
npm run build
$env:PORT=3110; npm run preview
```

1. Open `http://localhost:3110/not/there`: the unfinished corner. `curl.exe -I http://localhost:3110/not/there` says 404. The link leads to the wall.
2. On the wall, enter in the console: `document.querySelector('#__nuxt').__vue_app__.$nuxt.$router.push('/nowhere')`. Same page. Link and back button bring back one wall.
3. Open the wall, wait a few seconds, then go to `/some/page?x=1#part`. Stop the server and reload: the lamp is out, the address is unchanged.
4. *Try again* while the server is stopped: the page stays and says so. Start the server, *Try again*: the real 404. The same with `/?x=1#interests` ends on the wall.
5. Stop the server while looking at the wall: nothing happens, and you keep your place.

To get rid of the worker: developer tools, *Application*, *Service workers*, *Unregister*.

## Limits

- The offline page needs one earlier visit with a connection. Before that, and after Shift + reload, browsers show their own page.
- Only pages get it. A picture, a file or `/api/…` opened directly without a connection shows the browser's own page.
