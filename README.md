# Maglificio Selene

Sito vetrina in HTML, CSS e JavaScript nativi, senza vendita online o dipendenze frontend a pagamento.

Indirizzo attuale: https://daelionstudio.github.io/maglificioselene/

## GitHub Pages attuale

Il progetto funziona con la pubblicazione dalla radice del repository già utilizzata su GitHub Pages. CSS, script, immagini e collegamenti usano percorsi relativi: rimangono dentro `/maglificioselene/`, invece di puntare alla radice `daelionstudio.github.io/`.

Le pagine sono file HTML statici. Sul sito GitHub Pages verificato sono disponibili anche tramite URL senza estensione, per esempio `/maglificioselene/servizi`. La navigazione e la sitemap usano questi indirizzi. Non servono Apache, `.htaccess`, Python o Node sul servizio di hosting. Il file `.nojekyll` evita l’elaborazione Jekyll.

La pagina `404.html` usa percorsi espliciti del progetto per funzionare anche da un indirizzo inesistente annidato, per esempio `/maglificioselene/cartella/pagina-mancante`.

## Anteprima fedele all’indirizzo pubblico

```sh
npm run dev
```

Aprire http://127.0.0.1:4173/maglificioselene/ . Anche http://127.0.0.1:4173/ porta a questo percorso. In alternativa: `python3 scripts/serve.py`.

Il server Python è solo per lo sviluppo locale: riproduce il sottopercorso del repository e la risoluzione delle pagine HTML senza estensione. Non viene distribuito come backend. Un server statico generico può richiedere l’estensione `.html` durante l’anteprima; l’hosting GitHub Pages attuale è stato verificato direttamente.

## Controlli e pacchetto

```sh
npm run check
npm run build
```

Con l’anteprima attiva:

```sh
python3 scripts/check_http.py
```

I controlli verificano risorse, collegamenti e galleria nel sottopercorso, metadati univoci, canonical, sitemap, JSON-LD, transizioni, pagina 404 e i pacchetti generati per entrambi gli hosting, incluso un dominio Cloudflare alternativo. La build predefinita ricrea `dist/` per GitHub con le sole risorse pubbliche, incluso `.nojekyll`. Il generatore usa solo Node.js e nessun pacchetto esterno; Python è richiesto soltanto per i controlli locali e il server di anteprima. Per una pubblicazione manuale del pacchetto, usare il contenuto di `dist/` come radice del sito, mantenendo la struttura. Per la pubblicazione dal repository si possono utilizzare direttamente i file sorgente nella radice e la cartella `assets/`.

L’aggiornamento dei file locali non modifica il sito pubblico finché non viene pubblicata la nuova revisione su GitHub Pages.

## Struttura

- `index.html`: pagina iniziale.
- `chisiamo.html`, `servizi.html`, `dalfiloallamaglia.html`, `gallery.html`, `spaccio.html`, `contatti.html`: pagine dedicate.
- `styles.css`, `script.js`, `transition.js`: grafica, menu, galleria e transizioni.
- `assets/`: fotografie locali, logo della macchina da cucire e favicon originali.
- `crediti.html`: attribuzione ad Alvise Garberino, fonti e licenze.
- `privacy.html`: informazioni tecniche sulla navigazione, da completare con i dati reali di hosting e gestione della posta prima della pubblicazione definitiva.
- `sitemap.xml`, `robots.txt`: indicizzazione; la mappa HTML ridondante è stata rimossa.
- `site.config.json`: profili GitHub e Cloudflare con i rispettivi indirizzi pubblici. I sorgenti mantengono il profilo `sourceTarget`; la build genera i riferimenti per la destinazione richiesta senza modificarli.

## Licenze e contenuti

Tre fotografie Pexels con licenza gratuita per uso commerciale, autori e fonti indicati nei crediti. Sono immagini di repertorio, non fotografie dell’azienda o un catalogo di prodotti. Font di sistema: nessun file font distribuito o richiesta a Google Fonts. Logo e favicon della macchina da cucire sono originali del progetto.

Storia, lavorazioni, recapiti e orari derivano dal sito aziendale preesistente, consultato il 2 dicembre 2026. Non sono riproposti numeri potenzialmente superati su personale e volumi produttivi. Confermare gli orari con l’azienda. La privacy descrive il codice effettivo, senza cookie, storage, tracker o embed, ma richiede i dati reali del titolare su hosting e corrispondenza.

Le email e i numeri telefonici usano `mailto:` e `tel:`. Le indicazioni aprono Google Maps solo su richiesta. Nessun modulo simula invii o raccoglie dati.

## Migrazione a Cloudflare Pages

I percorsi relativi di CSS, immagini, script e pagine funzionano anche alla radice del dominio. La build specifica aggiorna tutti i riferimenti che devono essere assoluti: canonical, Open Graph, Twitter, URL e identificatori JSON-LD, sitemap, robots e risorse della pagina 404.

```sh
npm run build:github
npm run build:cloudflare
```

Entrambi i comandi producono `dist/`, sostituendo l’output precedente. Il profilo GitHub usa `https://daelionstudio.github.io/maglificioselene/`; quello Cloudflare usa `https://www.maglificioselene.it/`, configurabili in `site.config.json`. I sorgenti pubblicati da GitHub restano invariati, quindi preparare Cloudflare non rompe il sito attuale.

In Cloudflare Pages impostare:

- Framework: None.
- Build command: `npm run build:cloudflare`.
- Build output directory: `dist`.
- Nessuna funzione server, Worker o regola Apache richiesta.

Se il dominio finale sarà diverso, impostare la variabile di build `SITE_URL` con l’URL completo. In alternativa:

```sh
node scripts/build.mjs --target cloudflare --site-url https://nome-progetto.pages.dev/
```

Non serve modificare a mano i file HTML. La build Cloudflare omette `.nojekyll`. `404.html` è mantenuta per gli indirizzi inesistenti e gli URL `.html` sono gestiti dalla normalizzazione nativa di Cloudflare Pages. Non è introdotto un fallback che trasformi tutti gli errori in risposte 200.

Per verificare localmente l’output Cloudflare, lasciando attiva l’anteprima GitHub sulla porta 4173:

```sh
npm run dev:cloudflare
python3 scripts/check_http.py http://127.0.0.1:4174/
python3 scripts/check_site.py --directory dist --target cloudflare
```

L’anteprima Cloudflare si apre su http://127.0.0.1:4174/ . Se si utilizza un URL personalizzato, passarlo anche al controllo con `--site-url`. Il deploy e il collegamento del dominio sull’account Cloudflare restano operazioni separate, da effettuare al momento della migrazione.

Riferimenti: https://developers.cloudflare.com/pages/configuration/serving-pages/ e https://developers.cloudflare.com/pages/framework-guides/deploy-anything/

## SEO e responsive

Titoli e descrizioni specifici, Open Graph e Twitter Card, dati strutturati LocalBusiness, WebSite, WebPage e breadcrumb. Canonical e sitemap senza `.html`, riferiti all’indirizzo GitHub Pages attuale. La pagina 404 ha `noindex, follow`, nessun canonical e viene restituita con stato 404 per gli indirizzi mancanti. Non vengono inventati recensioni, coordinate o orari correnti.

Controllate le dieci pagine a 320, 390, 560, 768, 801, 1024, 1440, 1920 e 2560 CSS pixel. Il menu scorre su schermi bassi e in orizzontale; menu e footer hanno aree cliccabili di almeno 44 px. La scala tipografica ridotta del 10% è mantenuta. I controlli nel browser di anteprima non equivalgono a una certificazione su tutti i dispositivi fisici.

## Transizioni

I collegamenti interni rimangono link HTML nativi. Durante il passaggio compare la macchina da cucire, con ago e volantino animati. Click modificati, link esterni, email e telefono mantengono il comportamento nativo. Nessuna memorizzazione dei dati di navigazione. Con `prefers-reduced-motion` la transizione è disattivata; senza JavaScript pagine e menu restano accessibili. Il ripristino avanti/indietro rimuove esplicitamente la copertura.

Riferimenti visivi consultati: Hendrix Bar, Maglificio Beby e Gianangeli. Non sono stati riutilizzati codice, immagini o marchi di questi siti.
