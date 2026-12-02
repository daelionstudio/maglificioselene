# Maglificio Selene

Rifacimento del sito aziendale in HTML, CSS e JavaScript nativi. Nessuna vendita online, dipendenza frontend o servizio a pagamento. I file possono essere serviti da qualunque hosting statico. Node è opzionale e serve soltanto per le scorciatoie npm; Python serve solo per anteprima, controlli e confezionamento.

## Avvio

```sh
npm run dev
```

Aprire http://127.0.0.1:4173. In alternativa: `python3 -m http.server 4173 --bind 127.0.0.1`. È possibile anche aprire index.html direttamente in un browser.

## Controlli e pacchetto

```sh
npm run check
npm run build
```

Il controllo verifica sintassi JavaScript, risorse locali, destinazioni delle ancore, ID duplicati, testo alternativo e JSON-LD. Il comando build copia soltanto le risorse pubbliche in `dist/`; non è necessario installare pacchetti. Caricare il contenuto di `dist/` nella cartella pubblica dell’hosting. La pubblicazione sul dominio esistente non è stata effettuata.

## Struttura

- `index.html`: presentazione del maglificio e accesso ai percorsi principali.
- `chisiamo.html`, `servizi.html`, `dalfiloallamaglia.html`, `gallery.html`, `spaccio.html`, `contatti.html`: pagine autonome con navigazione condivisa.
- `styles.css`: layout responsive, stati focus, preferenza per movimento ridotto.
- `script.js`: menu mobile, fasi espandibili, galleria con dialog nativo e focus ripristinato, anno.
- `transition.js`: copertura con macchina da cucire animata durante i cambi pagina, senza framework o storage. La pagina corrente è indicata nella navigazione tramite `aria-current="page"`.
- `assets/`: fotografie locali, logo della macchina da cucire e favicon SVG originali.
- `crediti.html`: autori, fonti e licenze delle fotografie.
- `privacy.html`: informazioni tecniche sulla navigazione, da integrare con i dati reali di hosting e trattamento email prima della messa online.
- Gli indirizzi `.html` storici ospitano le relative pagine effettive e sono inclusi nella sitemap.
- `sitemap.xml`, `robots.txt`, metadati social, dati strutturati Organization e pagina 404.

## Immagini e licenze

Tre fotografie di repertorio Pexels con licenza gratuita per uso commerciale; crediti e link nella pagina dedicata. Non sono fotografie dell’azienda né un catalogo di prodotti. Nessun marchio, volto riconoscibile o testimonianza inventata. Font di sistema: nessun file font distribuito e nessuna richiesta a Google Fonts. Logo con macchina da cucire, animazioni CSS e favicon creati per questo progetto. Non sono una riproduzione del marchio storico.

## Contenuti

Informazioni ricavate dal sito aziendale il 2 dicembre 2026:

- https://www.maglificioselene.it/chisiamo.html
- https://www.maglificioselene.it/servizi.html
- https://www.maglificioselene.it/dalfiloallamaglia.html
- https://www.maglificioselene.it/spaccio.html
- https://www.maglificioselene.it/contatti.html

Non sono riproposti numeri potenzialmente superati su personale e volumi produttivi. Orari e recapiti derivano dal sito esistente: prima della pubblicazione confermarli con l’azienda. La privacy descrive il codice effettivo (niente cookie, storage, tracker o embed) ma non può attestare i trattamenti dell’hosting e della posta ancora sconosciuti. Integrare fornitore, basi giuridiche, destinatari, trasferimenti e conservazione con il titolare. Riferimento informativo: https://commission.europa.eu/law/law-topic/data-protection/information-individuals_en

Email e telefono usano `mailto:` e `tel:`; la mappa è un link esterno attivato dall’utente. Nessun modulo simula invii o raccoglie dati. Non sono implementati analytics o newsletter.

## Pubblicazione

Il dominio canonico configurato è https://www.maglificioselene.it/. Configurare HTTPS, risposta HTTP 404 per le pagine mancanti e conservare i percorsi HTML esistenti, ora pagine autonome. Personalizzare canonical, Open Graph e sitemap se si cambia dominio. L’hosting di anteprima non deve essere indicizzato. Il sito pubblico attuale non è stato modificato.

## Direzione visiva e transizioni

La home presenta nome, luogo e attività del maglificio; le altre pagine hanno composizioni specifiche. Testi più diretti e meno slogan, palette sobria approvata, nessuna nuova risorsa con licenze a pagamento.

Riferimenti consultati per direzione e comportamento, senza riutilizzarne codice, fotografie o marchi:

- https://visegarbe.github.io/hendrixbar/index.html — copertura a schermo intero con simbolo centrale durante la navigazione.
- https://www.beby.it/en/ — enfasi su fasi di lavorazione e storia aziendale.
- https://www.gianangeli.net/ — presentazione concreta delle attività di un maglificio.

Il click su un link interno verso un’altra pagina mostra per 520 ms il logo centrale su fondo blu profondo. La pagina di destinazione mantiene brevemente la copertura e la dissolve. Ago e volantino sono animati solo durante il passaggio. I link esterni, email, telefono, ancore, download e click modificati mantengono il comportamento nativo. Nessuna richiesta viene inviata da JavaScript e non vengono salvati cookie o dati di navigazione. Con `prefers-reduced-motion` la transizione è disattivata. Senza JavaScript tutte le pagine e il menu restano raggiungibili. Il ripristino da cache avanti/indietro rimuove la copertura in modo esplicito; un timeout nel documento evita blocchi se lo script principale non si carica.
