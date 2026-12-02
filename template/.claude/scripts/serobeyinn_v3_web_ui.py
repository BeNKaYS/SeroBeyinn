"""Static page, style and script of the optional web view (serobeyinn_v3_web.py).

Shipped as Python text because the update package carries only serobeyinn_v3*.py runtime files.
Nothing here loads from the network: no CDN, no web font, no remote image. The script builds
every element with textContent, never innerHTML, so vault text cannot become markup; the CSP
in serobeyinn_v3_web.py allows only these same-origin files. The palette follows the contributed
"Citrus" design (#423): dark slate surfaces with a lemon accent.
"""
import html

APP_CSS = r"""
:root {
  --zemin: #0a0e14; --panel: #161b22; --panel-2: #1c2026; --cizgi: #30363d;
  --metin: #dfe2eb; --soluk: #8b949e; --limon: #f9d71c; --limon-koyu: #f5c518;
  --yesil: #67df70; --kirmizi: #ffb4ab; --mavi: #8ab4f8;
  --yazi: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--zemin); color: var(--metin); font: 14px/1.5 var(--yazi); }
a { color: var(--limon); }
button, input, select, textarea { font: inherit; color: inherit; }
button { background: var(--limon); color: var(--zemin); border: 0; border-radius: 4px; padding: 6px 12px;
  font-weight: 600; cursor: pointer; }
button:hover { background: var(--limon-koyu); }
button:disabled { opacity: .5; cursor: not-allowed; }
button.ikincil { background: transparent; color: var(--metin); border: 1px solid var(--cizgi); }
button.ikincil:hover { border-color: var(--limon); color: var(--limon); }
input, select, textarea { background: var(--zemin); border: 1px solid var(--cizgi); border-radius: 4px; padding: 6px 8px; }
input:focus, select:focus, textarea:focus, button:focus-visible { outline: 2px solid var(--limon); outline-offset: 1px; }
.kabuk { display: grid; grid-template-columns: 220px 1fr; min-height: 100vh; }
.yan { background: var(--zemin); border-right: 1px solid var(--cizgi); padding: 16px 12px; display: flex;
  flex-direction: column; gap: 16px; position: sticky; top: 0; height: 100vh; }
.marka { display: flex; gap: 10px; align-items: flex-start; }
.marka .limon { font-size: 26px; line-height: 1.1; }
.marka-govde { min-width: 0; flex: 1; }
.marka-satir { display: flex; align-items: center; gap: 6px; }
.marka-satir strong { overflow-wrap: anywhere; line-height: 1.25; }
.marka-duzenle { background: transparent; color: var(--soluk); border: 1px solid transparent; padding: 1px 5px;
  font-size: 12px; border-radius: 4px; opacity: .7; }
.marka-duzenle:hover { background: var(--panel); border-color: var(--cizgi); color: var(--limon); opacity: 1; }
.marka-form { display: flex; flex-wrap: wrap; gap: 4px; margin: 4px 0; }
.marka-form input { width: 100%; padding: 4px 6px; font-size: 13px; }
.marka-form button { padding: 3px 8px; font-size: 12px; }
.marka small { display: block; color: var(--soluk); font-family: var(--mono); font-size: 11px; word-break: break-all; }
.yan nav { display: flex; flex-direction: column; gap: 2px; }
.yan nav a { color: var(--metin); text-decoration: none; padding: 7px 10px; border-radius: 4px; }
.yan nav a:hover { background: var(--panel); color: var(--limon); }
.yan nav a.secili { background: var(--panel-2); color: var(--limon); box-shadow: inset 2px 0 0 var(--limon); font-weight: 600; }
.yan .alt { margin-top: auto; display: flex; flex-direction: column; gap: 8px; }
main { padding: 20px 24px; min-width: 0; }
h1 { font-size: 20px; margin: 0 0 4px; }
h2 { font-size: 15px; margin: 0 0 10px; color: var(--limon); }
.aciklama { color: var(--soluk); margin: 0 0 16px; }
[hidden] { display: none !important; }
.izgara { display: grid; grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); gap: 12px; margin-bottom: 18px; }
.kart { background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; padding: 12px 14px; }
.kart-bag { display: flex; flex-direction: column; gap: 5px; text-decoration: none; color: inherit; }
.kart-bag:hover, .kart-bag:focus-visible { border-color: var(--limon); background: var(--panel-2); }
.kart .etiket { color: var(--soluk); font-size: 11px; text-transform: uppercase; letter-spacing: .04em; }
.kart .deger { font-family: var(--mono); font-size: 20px; font-weight: 600; line-height: 1.25; }
.kart .alt-not { color: var(--soluk); font-size: 12px; }
.kokpit-ust { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 10px; }
.kokpit-ust-sol { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
.kokpit-ust-sag { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.kokpit-arama { display: flex; gap: 6px; align-items: center; }
.kokpit-arama input { width: 210px; }
.kokpit-ikili { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 18px; align-items: start; }
.kokpit-sutun { display: flex; flex-direction: column; gap: 18px; min-width: 0; }
.kokpit-bolum { background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; padding: 14px; }
.bolum-baslik { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }
.bolum-baslik h2 { margin: 0; }
.bolum-baslik a { font-size: 12px; text-decoration: none; }
.bolum-baslik a:hover { text-decoration: underline; }
.hizli-form { display: flex; gap: 8px; margin-bottom: 10px; }
.hizli-form input { flex: 1; min-width: 0; }
.odak-satir { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
.odak-bilgi { min-width: 0; flex: 1; }
.odak-bilgi strong { display: block; overflow-wrap: anywhere; }
.odak-satir select { width: auto; min-width: 112px; }
.dikkat-izgara { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
.dikkat-kutu { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 9px 11px;
  border-radius: 5px; border: 1px solid var(--cizgi); background: var(--panel-2); color: inherit; text-decoration: none; }
.dikkat-kutu:hover { border-color: var(--limon); }
.dikkat-kutu .sayi { font-family: var(--mono); font-size: 15px; font-weight: 600; }
.hafiza-alt { margin-top: 10px; display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }
.rozet { display: inline-block; font-family: var(--mono); font-size: 11px; padding: 1px 7px; border-radius: 10px;
  border: 1px solid var(--cizgi); color: var(--soluk); }
.rozet.iyi { color: var(--yesil); border-color: var(--yesil); }
.rozet.uyari { color: var(--limon); border-color: var(--limon); }
.rozet.kotu { color: var(--kirmizi); border-color: var(--kirmizi); }
.liste { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
.liste li { background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; padding: 10px 12px; }
.ust-bilgi { color: var(--soluk); font-family: var(--mono); font-size: 11px; display: flex; gap: 8px; flex-wrap: wrap; }
.ozet { white-space: pre-wrap; overflow-wrap: anywhere; }
.arac-cubugu { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }
.pano { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; align-items: start; padding-bottom: 8px; }
.sutun { background: var(--panel); border: 1px solid var(--cizgi); border-top: 3px solid var(--cizgi); border-radius: 6px; padding: 10px; min-height: 160px; transition: border-color .15s, background .15s; }
.sutun.s-inbox { border-top-color: var(--mavi); }
.sutun.s-active { border-top-color: var(--limon); }
.sutun.s-waiting { border-top-color: #a371f7; }
.sutun.s-blocked { border-top-color: var(--kirmizi); }
.sutun.s-done { border-top-color: var(--yesil); }
.sutun.s-cancelled { border-top-color: var(--soluk); }
.sutun.hedef { border-color: var(--limon); background: rgba(0, 255, 65, 0.06); }
.sutun h3 { font-size: 12px; margin: 0 0 6px; color: var(--metin); text-transform: uppercase; letter-spacing: .05em;
  display: flex; justify-content: space-between; align-items: center; }
.sutun-aciklama { color: var(--soluk); font-size: 11px; margin: 0 0 10px; line-height: 1.35; }
.sutun .bos-sutun { color: var(--soluk); font-size: 12px; font-style: italic; text-align: center; padding: 18px 8px;
  border: 1px dashed var(--cizgi); border-radius: 5px; }
.gorev { background: var(--panel-2); border: 1px solid var(--cizgi); border-radius: 6px; padding: 10px; margin-bottom: 8px;
  display: flex; flex-direction: column; gap: 6px; transition: border-color .15s, opacity .15s; }
.gorev:hover { border-color: #485260; }
.gorev[draggable="true"] { cursor: grab; }
.gorev.surukleniyor { opacity: .45; border-color: var(--limon); }
.gorev-baslik { background: transparent; border: 0; padding: 0; color: var(--metin); text-align: left; font-weight: 600;
  cursor: pointer; overflow-wrap: anywhere; line-height: 1.35; }
.gorev-baslik:hover { background: transparent; color: var(--limon); text-decoration: underline; }
.gorev-ozet { color: var(--soluk); font-size: 12px; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2;
  -webkit-box-orient: vertical; overflow: hidden; }
.gorev-alt { display: flex; gap: 6px; align-items: center; margin-top: 2px; }
.gorev-alt select { flex: 1; font-size: 12px; padding: 4px 6px; }
.gorev-ozet-serit { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.gorev-detay { background: var(--panel); border: 1px solid var(--limon); border-radius: 6px; padding: 14px; margin-bottom: 14px; }
.gorev-detay pre.onizleme { max-height: 36vh; margin-top: 8px; }
.gorev-arac { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin-bottom: 12px; }
.gorev-arac input[type="search"] { min-width: 190px; flex: 1; max-width: 300px; }
form.form { display: grid; gap: 8px; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); align-items: end;
  background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; padding: 12px; margin-bottom: 16px; }
form.form label { display: flex; flex-direction: column; gap: 4px; color: var(--soluk); font-size: 12px; }
form.form .genis { grid-column: 1 / -1; }
.ikili { display: grid; grid-template-columns: minmax(260px, 1fr) minmax(300px, 1.3fr); gap: 16px; align-items: start; }
.gozden-sol { display: flex; flex-direction: column; gap: 14px; min-width: 0; }
.gozden-sag { position: sticky; top: 18px; min-width: 0; }
button.kaynak-btn { background: transparent; color: var(--limon); border: 1px solid var(--cizgi); border-radius: 4px;
  padding: 1px 7px; font-family: var(--mono); font-size: 11px; font-weight: 500; }
button.kaynak-btn:hover { border-color: var(--limon); background: var(--panel-2); }
.sonuc { cursor: pointer; transition: border-color .15s, background .15s; }
.sonuc:hover, .sonuc:focus { border-color: var(--limon); outline: none; }
.sonuc.secili { border-color: var(--limon); background: var(--panel-2); box-shadow: inset 2px 0 0 var(--limon); }
.arama-panel { margin-bottom: 14px; }
.arama-kutu { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.arama-kutu input { flex: 1; min-width: 220px; padding: 8px 10px; font-size: 14px; }
#onizleme-meta { margin-bottom: 8px; }
.arama-meta { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 10px; }
.arama-ozet { color: var(--soluk); font-size: 13px; margin-top: 4px; line-height: 1.45; }
mark.vurgu { background: rgba(0, 255, 65, 0.22); color: var(--limon); border-radius: 2px; padding: 0 2px; }
.onizleme { background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; padding: 14px 16px;
  overflow-wrap: anywhere; max-height: 70vh; overflow: auto; margin: 0; line-height: 1.65; }
.md-okuma h1, .md-okuma h2, .md-okuma h3, .md-okuma h4 { color: var(--limon); margin: 14px 0 6px; line-height: 1.3; }
.md-okuma h1 { font-size: 18px; border-bottom: 1px solid var(--cizgi); padding-bottom: 4px; }
.md-okuma h2 { font-size: 15px; }
.md-okuma h3, .md-okuma h4 { font-size: 14px; color: var(--mavi); }
.md-okuma > :first-child { margin-top: 0; }
.md-okuma p { margin: 0 0 10px; }
.md-okuma ul, .md-okuma ol { margin: 0 0 10px; padding-left: 20px; }
.md-okuma li { margin: 3px 0; }
.md-okuma blockquote { margin: 8px 0; padding: 4px 12px; border-left: 3px solid var(--limon); color: var(--soluk); background: var(--panel-2); border-radius: 0 4px 4px 0; }
.md-okuma pre { background: var(--zemin); border: 1px solid var(--cizgi); border-radius: 5px; padding: 10px 12px; overflow-x: auto; margin: 8px 0; }
.md-okuma code { font-family: var(--mono); font-size: 12px; background: var(--panel-2); padding: 1px 5px; border-radius: 3px; color: var(--mavi); }
.md-okuma pre code { background: transparent; padding: 0; color: var(--metin); }
.md-okuma hr { border: 0; border-top: 1px solid var(--cizgi); margin: 12px 0; }
.md-okuma table { width: 100%; border-collapse: collapse; margin: 8px 0; font-size: 13px; }
.md-okuma th, .md-okuma td { border: 1px solid var(--cizgi); padding: 5px 8px; text-align: left; }
.md-okuma th { background: var(--panel-2); color: var(--limon); }
.md-okuma .md-wiki { color: var(--limon); background: var(--panel-2); padding: 1px 6px; border-radius: 4px; font-size: 13px; }
.md-okuma .md-bag { color: var(--mavi); text-decoration: underline; }
.makbuz-gun { margin: 16px 0 8px; display: flex; align-items: center; gap: 8px; color: var(--limon); font-size: 13px; font-weight: 600; }
.makbuz-gun::after { content: ''; flex: 1; height: 1px; background: var(--cizgi); }
.makbuz-kart { display: flex; flex-direction: column; gap: 8px; }
.makbuz-ust { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
.makbuz-saat { font-family: var(--mono); font-size: 12px; color: var(--limon); }
.makbuz-kaynaklar { display: flex; gap: 6px; flex-wrap: wrap; }
.kaynak-etiket { font-family: var(--mono); font-size: 11px; padding: 2px 7px; border-radius: 4px;
  background: var(--panel-2); border: 1px solid var(--cizgi); color: var(--mavi); word-break: break-all; }
.makbuz-ozet { white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.55; color: var(--metin); }
.makbuz-ozet.gizli { color: var(--soluk); font-style: italic; }
.hafiza-rehber { background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; padding: 12px 14px; margin-bottom: 16px; }
.hafiza-rehber summary { cursor: pointer; font-weight: 600; color: var(--limon); list-style: none; display: flex; align-items: center; justify-content: space-between; }
.hafiza-rehber summary::after { content: 'Aç / Gizle'; font-size: 11px; color: var(--soluk); font-weight: 400; }
.hafiza-rehber p { margin: 8px 0; color: var(--metin); line-height: 1.55; }
.hafiza-rehber ul { margin: 8px 0 4px; padding-left: 18px; display: grid; gap: 4px; color: var(--soluk); font-size: 13px; }
.hafiza-rehber strong { color: var(--metin); }
.doluluk-cubuk { width: 100%; height: 8px; background: var(--zemin); border: 1px solid var(--cizgi); border-radius: 99px; overflow: hidden; margin-top: 6px; }
.doluluk-ic { height: 100%; background: var(--yesil); border-radius: 99px; transition: width .2s ease; }
.doluluk-ic.uyari { background: var(--limon); }
.doluluk-ic.kotu { background: var(--kirmizi); }
.hafiza-aksiyon { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--cizgi); }
a.dugme-bag { display: inline-flex; align-items: center; text-decoration: none; background: transparent;
  color: var(--metin); border: 1px solid var(--cizgi); border-radius: 4px; padding: 6px 12px; font-weight: 600; }
a.dugme-bag:hover { border-color: var(--limon); color: var(--limon); }
.yardim-izgara { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 12px; margin-bottom: 16px; }
.yardim-kart { background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; padding: 14px 16px; }
.yardim-kart h3 { margin: 0 0 6px; font-size: 14px; color: var(--limon); display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.yardim-kart p { margin: 0 0 8px; color: var(--metin); font-size: 13px; line-height: 1.55; }
.yardim-kart ul { margin: 0; padding-left: 18px; display: grid; gap: 5px; color: var(--soluk); font-size: 13px; line-height: 1.5; }
.yardim-kart strong { color: var(--metin); }
.yardim-kart code { font-family: var(--mono); font-size: 12px; background: var(--panel-2); color: var(--mavi); padding: 1px 5px; border-radius: 3px; }
.yardim-tablo { width: 100%; border-collapse: collapse; font-size: 13px; background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px; overflow: hidden; margin-bottom: 16px; }
.yardim-tablo th, .yardim-tablo td { border-bottom: 1px solid var(--cizgi); padding: 9px 12px; text-align: left; vertical-align: top; }
.yardim-tablo th { background: var(--panel-2); color: var(--limon); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }
.yardim-tablo code { font-family: var(--mono); font-size: 12px; color: var(--mavi); background: var(--panel-2); padding: 1px 5px; border-radius: 3px; }
button.gelistirici-btn { background: #070d0a; color: #00ff41; border: 1px solid #1a3a1a; font-family: var(--mono);
  font-size: 12px; font-weight: 700; padding: 6px 10px; border-radius: 6px; }
button.gelistirici-btn:hover { background: #0d200d; border-color: #00ff41; box-shadow: 0 0 10px rgba(0, 255, 65, .28); }
dialog.gelistirici-modal { padding: 14px; border: 1px solid #1a3a1a; border-radius: 12px; background: #0a0a0a;
  background-image: repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0, 255, 65, .02) 2px, rgba(0, 255, 65, .02) 4px);
  color: #00ff41; max-width: 760px; width: calc(100% - 24px); max-height: 90vh; overflow: auto;
  box-shadow: 0 0 0 1px rgba(0, 255, 65, .10), 0 0 35px rgba(0, 255, 65, .14), 0 24px 60px rgba(0, 0, 0, .82); }
dialog.gelistirici-modal::backdrop { background: rgba(0, 0, 0, .82); }
.dev-card { border: 1px solid #1a3a1a; background: #0f1a0f;
  box-shadow: 0 0 0 1px rgba(0, 255, 65, .08), 0 0 30px rgba(0, 255, 65, .10); }
.dev-ust { display: flex; align-items: center; justify-content: space-between; padding: 8px 14px;
  background: #0d200d; border-bottom: 1px solid #1a3a1a; font-family: var(--mono); font-size: 11px; color: #4a8a4a; letter-spacing: .05em; }
.dev-noktalar { display: flex; align-items: center; gap: 7px; }
.dev-nokta { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
.dev-nokta.k { background: #3a1a1a; border: 1px solid #5a2a2a; }
.dev-nokta.s { background: #2a2a0a; border: 1px solid #4a4a0a; }
.dev-nokta.y { background: #0a2a0a; border: 1px solid #1a3a1a; }
.dev-kapat { background: transparent; color: #4a8a4a; border: 1px solid #1a3a1a; padding: 1px 8px; font-size: 15px; line-height: 1.2; }
.dev-kapat:hover { background: #143214; border-color: #00ff41; color: #00ff41; }
.dev-govde { padding: 24px 28px 20px; font-family: var(--mono); }
.dev-komut { font-size: 13px; color: #4a8a4a; margin-bottom: 4px; }
.dev-komut span { color: #00ff41; }
.dev-ad { font-size: 42px; line-height: 1.05; letter-spacing: 2px; font-weight: 700; color: #00ff41;
  text-shadow: 0 0 8px #00ff41, 0 0 20px rgba(0, 255, 65, .35); animation: devFlicker 6s infinite; }
@keyframes devFlicker { 0%, 95%, 100% { opacity: 1; } 96% { opacity: .92; } 97% { opacity: 1; } 98% { opacity: .95; } }
.dev-mahlas { font-size: 14px; color: #00c832; margin-top: 4px; letter-spacing: .15em; }
.dev-mahlas::before { content: '> '; color: #4a8a4a; }
.dev-unvan { font-size: 12px; color: #4a8a4a; margin-top: 6px; letter-spacing: .08em; }
.dev-unvan::before { content: '# '; }
.dev-divider { border: 0; border-top: 1px solid #1a3a1a; margin: 20px 0; position: relative; }
.dev-divider::before { content: attr(data-label); position: absolute; top: -9px; left: 16px; background: #0f1a0f;
  padding: 0 8px; font-size: 11px; color: #4a8a4a; letter-spacing: .1em; }
.dev-metin { font-size: 12px; color: #4a8a4a; line-height: 1.75; margin: 0; }
.dev-metin strong { color: #00ff41; font-weight: 600; }
.dev-ikili { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.dev-beceri { margin-bottom: 10px; }
.dev-beceri-ust { display: flex; justify-content: space-between; font-size: 11px; color: #4a8a4a; margin-bottom: 4px; }
.dev-beceri-ust span:last-child { color: #00ff41; }
.dev-cubuk { height: 8px; background: #0d200d; border: 1px solid #1a3a1a; position: relative; overflow: hidden; }
.dev-dolgu { height: 100%; width: 0; background: linear-gradient(90deg, #005a15, #00ff41);
  transition: width 1.1s cubic-bezier(.4, 0, .2, 1); box-shadow: 0 0 8px rgba(0, 255, 65, .35); position: relative; }
.dev-dolgu::after { content: ''; position: absolute; top: 0; right: -20px; width: 20px; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(0, 255, 65, .45)); animation: devScan 2s linear infinite; }
@keyframes devScan { from { transform: translateX(-100px); } to { transform: translateX(100px); } }
.dev-rozetler { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 12px; }
.dev-rozet { font-size: 11px; padding: 3px 9px; border: 1px solid #1a3a1a; color: #4a8a4a; background: transparent;
  letter-spacing: .05em; transition: all .2s; }
.dev-rozet:hover { border-color: #00ff41; color: #00ff41; box-shadow: 0 0 6px rgba(0, 255, 65, .35); }
.dev-qr-alan { display: flex; flex-direction: column; align-items: center; gap: 10px; margin-bottom: 14px; }
.dev-qr-sekmeler { display: flex; gap: 8px; }
.dev-qr-tab { font-size: 11px; padding: 3px 10px; border: 1px solid #1a3a1a; background: transparent; color: #4a8a4a;
  font-family: var(--mono); font-weight: 500; border-radius: 0; }
.dev-qr-tab.secili, .dev-qr-tab:hover { border-color: #00ff41; color: #00ff41; background: #0d200d; }
#dev-qr { border: 2px solid #1a3a1a; padding: 6px; background: #0a0a0a; box-shadow: 0 0 10px rgba(0, 255, 65, .35); display: block; }
.dev-qr-etiket { font-size: 11px; color: #4a8a4a; letter-spacing: .08em; }
.dev-qr-etiket::after { content: '█'; color: #00ff41; animation: devBlink 1s step-end infinite; margin-left: 2px; }
@keyframes devBlink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }
.dev-iletisim { display: flex; flex-direction: column; gap: 8px; }
.dev-bag { display: flex; align-items: center; gap: 10px; padding: 7px 10px; border: 1px solid transparent;
  background: transparent; color: #4a8a4a; text-decoration: none; font-size: 12px; width: 100%; font-family: var(--mono);
  font-weight: 500; border-radius: 0; text-align: left; }
.dev-bag:hover { border-color: #1a3a1a; color: #00ff41; background: #0d200d; box-shadow: inset 0 0 10px rgba(0, 255, 65, .06); }
.dev-bag small { color: #4a8a4a; font-size: 10px; margin-left: auto; }
.dev-alt { margin-top: 20px; padding-top: 14px; border-top: 1px solid #1a3a1a; display: flex; justify-content: space-between;
  align-items: center; flex-wrap: wrap; gap: 8px; font-size: 12px; color: #4a8a4a; }
.dev-alinti { font-style: italic; }
.dev-alinti::before { content: '> '; color: #1a4a1a; }
.dev-sayac { font-size: 11px; color: #1a4a1a; }
@media (max-width: 640px) { .dev-ikili { grid-template-columns: 1fr; } .dev-ad { font-size: 32px; } .dev-govde { padding: 18px 16px; } }
meter { width: 100%; height: 10px; }
.bos { color: var(--soluk); font-style: italic; }
#bildirim { position: fixed; right: 16px; bottom: 16px; display: flex; flex-direction: column; gap: 6px; z-index: 10; }
#bildirim div { background: var(--panel); border: 1px solid var(--limon); border-radius: 6px; padding: 8px 12px; max-width: 420px; }
#bildirim div.hata { border-color: var(--kirmizi); }
.kilit { min-height: 100vh; display: flex; align-items: center; justify-content: center; }
.kilit .marka { justify-content: center; }
.kilit .kart { max-width: 420px; width: 100%; text-align: center; padding: 28px; }
.kilit form { display: flex; flex-direction: column; gap: 10px; margin-top: 14px; }
.kapandi { position: fixed; inset: 0; background: rgba(10, 14, 20, .94); display: flex; align-items: center; justify-content: center;
  font-size: 18px; z-index: 20; }
.graf-kutu { position: relative; background: var(--panel); border: 1px solid var(--cizgi); border-radius: 6px;
  overflow: hidden; height: 68vh; min-height: 360px; }
.graf-kutu.beyin { background: radial-gradient(ellipse 58% 64% at 50% 50%, rgba(16, 76, 172, 0.28) 0%, rgba(8, 22, 52, 0.14) 48%, transparent 78%);
  border-color: transparent; }
#graf-tuval { display: block; width: 100%; height: 100%; cursor: grab; touch-action: none; }
#graf-tuval:active { cursor: grabbing; }
.graf-ikili { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(300px, 1fr); gap: 16px; align-items: start; }
.graf-sag { display: flex; flex-direction: column; gap: 10px; min-width: 0; }
#graf-icerik { max-height: 68vh; margin: 0; }
.graf-aciklama { margin-top: 10px; }
.graf-lejant { display: flex; gap: 6px; flex-wrap: wrap; color: var(--soluk); font-size: 12px; }
.graf-lejant .graf-filtre { background: transparent; color: var(--soluk); border: 1px solid var(--cizgi);
  border-radius: 12px; padding: 3px 9px; font-weight: 500; font-size: 12px; display: inline-flex; align-items: center; gap: 5px; }
.graf-lejant .graf-filtre:hover { border-color: var(--limon); color: var(--metin); background: var(--panel); }
.graf-lejant .graf-filtre.secili { border-color: var(--limon); color: var(--limon); background: var(--panel-2); font-weight: 600; }
.graf-lejant i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; }
.graf-lejant .n-knowledge { background: #f9d71c; }
.graf-lejant .n-tasks { background: #67df70; }
.graf-lejant .n-daily { background: #8ab4f8; }
.graf-lejant .n-companion { background: #ffb4ab; }
.graf-lejant .n-diger { background: #7dd3fc; }
/* ---- Cila katmanı: daha derin yüzeyler, yumuşak köşe/gölge, net odak, hareket ---- */
:root {
  --zemin: #0b0f15; --panel: #131922; --panel-2: #1a212c; --cizgi: #263040;
  --metin: #e6e9f0; --soluk: #8a94a6;
  --yaricap: 10px; --golge: 0 1px 2px rgba(0, 0, 0, .35), 0 6px 18px rgba(0, 0, 0, .22);
  --gec: .1s ease-out;
}
html { scrollbar-color: #2a3444 transparent; scrollbar-width: thin; }
body { font-size: 14.5px; line-height: 1.55; -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility;
  background: radial-gradient(900px 420px at 85% -120px, rgba(0, 255, 65, .06), transparent 70%), var(--zemin); background-attachment: fixed; }
::selection { background: rgba(0, 255, 65, .3); }
h1 { font-size: 24px; font-weight: 700; letter-spacing: -.01em; }
h2 { font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
main { padding: 28px clamp(18px, 3.2vw, 44px) 56px; max-width: 1480px; }
button { border-radius: 8px; padding: 7px 14px; transition: background var(--gec), border-color var(--gec), color var(--gec), transform var(--gec), box-shadow var(--gec); }
button:hover:not(:disabled) { box-shadow: 0 4px 14px rgba(0, 255, 65, .22); }
button:active:not(:disabled) { transform: translateY(1px); }
button.ikincil:hover:not(:disabled), a.dugme-bag:hover { box-shadow: none; background: var(--panel-2); }
a.dugme-bag { border-radius: 8px; transition: all var(--gec); }
input, select, textarea { border-radius: 8px; padding: 8px 11px; background: #0d1219; transition: border-color var(--gec), box-shadow var(--gec); }
input:hover, select:hover, textarea:hover { border-color: #38465b; }
input:focus, select:focus, textarea:focus { outline: none; border-color: var(--limon); box-shadow: 0 0 0 3px rgba(0, 255, 65, .16); }
button:focus-visible, a:focus-visible { outline: 2px solid var(--limon); outline-offset: 2px; border-radius: 8px; }
.yan { width: 240px; background: linear-gradient(180deg, #0e131b, #0a0e14); padding: 20px 14px; gap: 20px; }
.kabuk { grid-template-columns: 240px 1fr; }
.marka { padding: 4px 4px 14px; border-bottom: 1px solid var(--cizgi); }
.marka .limon { display: grid; place-items: center; width: 40px; height: 40px; flex: none; font-size: 22px; line-height: 1;
  background: linear-gradient(145deg, rgba(0, 255, 65, .22), rgba(0, 255, 65, .05)); border: 1px solid rgba(0, 255, 65, .3); border-radius: 11px; }
.marka-satir strong { font-size: 15px; letter-spacing: -.01em; }
.yan nav { gap: 3px; }
.yan nav a { padding: 9px 12px; border-radius: 8px; color: #c4cbd8; font-weight: 500; transition: background var(--gec), color var(--gec); }
.yan nav a:hover { background: var(--panel); color: var(--metin); }
.nav-etiket { margin: 12px 12px 3px; font-size: 10.5px; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; color: #5d6879; }
.nav-etiket:first-child { margin-top: 0; }
.yan nav a { display: flex; align-items: center; justify-content: space-between; }
.nav-kisayol { font-family: var(--mono); font-size: 11px; color: var(--soluk); background: var(--panel-2); border: 1px solid var(--cizgi); border-bottom-width: 2px; border-radius: 5px; padding: 0 6px; line-height: 17px; }
.yan nav a.secili { background: linear-gradient(90deg, rgba(0, 255, 65, .14), rgba(0, 255, 65, .03)); color: var(--limon);
  box-shadow: inset 3px 0 0 var(--limon); }
.yan .alt { padding-top: 14px; border-top: 1px solid var(--cizgi); }
.yan .alt button { width: 100%; }
.kart, .kokpit-bolum, .liste li, .hafiza-rehber, .yardim-kart, .gorev-detay, form.form, .onizleme {
  border-radius: var(--yaricap); box-shadow: var(--golge); }
.kart { padding: 15px 17px; background: linear-gradient(180deg, var(--panel-2), var(--panel)); }
.kart .etiket { font-weight: 600; letter-spacing: .07em; }
.kart .deger { font-size: 24px; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }
.kart-bag { transition: transform var(--gec), border-color var(--gec), box-shadow var(--gec), background var(--gec); }
.kart-bag:hover, .kart-bag:focus-visible { transform: translateY(-2px); box-shadow: 0 10px 26px rgba(0, 0, 0, .38), 0 0 0 1px rgba(0, 255, 65, .25); }
.izgara { gap: 14px; margin-bottom: 22px; }
.kokpit-bolum { padding: 18px; }
.bolum-baslik { padding-bottom: 10px; border-bottom: 1px solid var(--cizgi); margin-bottom: 14px; }
.bolum-baslik a { color: var(--soluk); transition: color var(--gec); }
.bolum-baslik a:hover { color: var(--limon); text-decoration: none; }
.liste li { box-shadow: none; background: var(--panel-2); transition: border-color var(--gec), transform var(--gec); }
.liste li:hover { border-color: #3a4960; }
.dikkat-kutu { border-radius: 8px; transition: border-color var(--gec), transform var(--gec); }
.dikkat-kutu:hover { transform: translateY(-1px); }
.rozet { padding: 2px 9px; font-weight: 600; background: rgba(255, 255, 255, .03); }
.rozet.iyi { background: rgba(103, 223, 112, .1); }
.rozet.uyari { background: rgba(0, 255, 65, .1); }
.rozet.kotu { background: rgba(255, 180, 171, .1); }
.sutun { border-radius: var(--yaricap); padding: 12px; box-shadow: var(--golge); }
.gorev { border-radius: 9px; padding: 12px; transition: border-color var(--gec), transform var(--gec), box-shadow var(--gec), opacity var(--gec); }
.gorev:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(0, 0, 0, .35); }
.gorev.surukleniyor { transform: rotate(1.2deg) scale(.98); }
.sonuc { border-radius: var(--yaricap); }
.sonuc:hover { transform: translateY(-1px); }
.onizleme { line-height: 1.7; }
.md-okuma h1, .md-okuma h2 { text-transform: none; letter-spacing: -.005em; }
.md-okuma pre, .md-okuma blockquote, .md-okuma table { border-radius: 8px; }
.makbuz-gun { margin-top: 22px; text-transform: uppercase; letter-spacing: .06em; font-size: 12px; }
.doluluk-cubuk { height: 10px; }
.doluluk-ic { background: linear-gradient(90deg, #3fbf4a, var(--yesil)); }
.yardim-tablo { border-radius: var(--yaricap); }
.yardim-tablo tr:last-child td { border-bottom: 0; }
.graf-kutu { border-radius: var(--yaricap); }
.graf-lejant .graf-filtre { transition: all var(--gec); }
#bildirim div { border-radius: 10px; box-shadow: 0 10px 30px rgba(0, 0, 0, .5); animation: bildirimGir .22s cubic-bezier(.2, .7, .3, 1); }
.gorev, .sutun, .liste li { min-width: 0; }
.sm-kurulum { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; padding: 18px !important; border-style: dashed !important; }
.sm-kurulum p { margin: 0; }
.sm-aktarilan-kutu { margin-bottom: 16px; }
.sm-aktarilan-kutu .liste { max-height: 280px; overflow: auto; }
.sm-aktarim { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.sm-aktarim.silindi { opacity: .6; }
.sm-kart.gizli { opacity: .65; border-style: dashed; }
.sm-aktarim-ana { min-width: 0; display: flex; flex-direction: column; gap: 4px; }
.sm-yol { font-family: var(--mono); font-size: 11px; color: var(--soluk); overflow-wrap: anywhere; }
.sm-secenek { display: inline-flex; align-items: center; gap: 6px; color: var(--soluk); font-size: 12px; font-family: var(--mono); cursor: pointer; }
.sm-secenek input { width: auto; }
.sm-kurulum { align-items: stretch !important; }
.sm-komut { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; background: var(--zemin); border: 1px solid var(--cizgi); border-radius: 8px; padding: 8px 10px; }
.sm-komut-etiket { flex: 0 0 110px; color: var(--soluk); font-size: 11px; text-transform: uppercase; letter-spacing: .06em; }
.sm-komut code { flex: 1; min-width: 0; font-family: var(--mono); font-size: 12px; color: var(--mavi); overflow-wrap: anywhere; user-select: all; }
.sm-kart { display: flex; flex-direction: column; gap: 8px; }
.sm-kart .sm-metin { color: var(--soluk); font-size: 13px; line-height: 1.5; }
.sm-kart .gorev-alt { margin-top: 0; }
.sm-kart .gorev-alt button { flex: 0 0 auto; }
.gorev .ust-bilgi { min-width: 0; max-width: 100%; }
.gorev .ust-bilgi > * { min-width: 0; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rozet { max-width: 100%; vertical-align: middle; }
@keyframes bildirimGir { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
.gorunum:not([hidden]) { animation: gorunumGir .1s ease-out; }
@keyframes gorunumGir { from { opacity: .4; } to { opacity: 1; } }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb { background: #2a3444; border-radius: 10px; border: 2px solid transparent; background-clip: padding-box; }
::-webkit-scrollbar-thumb:hover { background: #3a4960; background-clip: padding-box; border: 2px solid transparent; }
/* ---- Terminal / Matrix teması (sero-mem ile aynı tasarım dili) ---- */
:root {
  --zemin: #060a07; --panel: #0e1711; --panel-2: #132018; --cizgi: rgba(0, 255, 65, 0.16);
  --kenar-guclu: rgba(0, 255, 65, 0.38); --vurgu-soluk: rgba(0, 255, 65, 0.12); --yan-zemin: #0a100c; --girdi: #070d09;
  --metin: #dff6e4; --soluk: #7aa384; --silik: #4c6e55;
  --limon: #00ff41; --limon-koyu: #4ade80; --yesil: #4ade80; --kirmizi: #f87171; --mavi: #38bdf8; --uyari: #fbbf24;
  --yazi: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif;
  --mono: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
  --yaricap: 8px; --golge: none; --ana-pad: clamp(16px, 2.4vw, 30px);
}
html, body { background: var(--zemin); }
body { background: var(--zemin); font-family: var(--yazi); font-size: 14px; }
body::before { content: ''; position: fixed; inset: 0; pointer-events: none; z-index: 9999;
  background: repeating-linear-gradient(0deg, rgba(0, 255, 65, 0.018) 0, rgba(0, 255, 65, 0.018) 1px, transparent 1px, transparent 3px); }
::selection { background: rgba(0, 255, 65, .28); color: #fff; }
html { scrollbar-color: rgba(0, 255, 65, .3) transparent; }
::-webkit-scrollbar-thumb { background: rgba(0, 255, 65, .28); background-clip: padding-box; border: 2px solid transparent; }
::-webkit-scrollbar-thumb:hover { background: rgba(0, 255, 65, .5); background-clip: padding-box; border: 2px solid transparent; }
a { color: var(--limon-koyu); }
/* Düğmeler: ana = soluk yeşil dolgu + yeşil çerçeve, ikincil = kart zemini */
button, a.dugme-bag { font-family: var(--mono); font-size: 12px; font-weight: 600; border-radius: 6px; padding: 7px 12px; }
button { background: var(--vurgu-soluk); color: var(--limon); border: 1px solid var(--limon); }
button:hover:not(:disabled) { background: rgba(0, 255, 65, .22); box-shadow: none; }
button.ikincil, a.dugme-bag { background: var(--panel); color: var(--metin); border: 1px solid var(--cizgi); }
button.ikincil:hover:not(:disabled), a.dugme-bag:hover { background: var(--panel-2); border-color: var(--limon); color: var(--limon); }
button:focus-visible, a:focus-visible { outline: 2px solid var(--limon); outline-offset: 2px; }
input, select, textarea { background: var(--girdi); border: 1px solid var(--cizgi); color: var(--metin); border-radius: 6px;
  padding: 7px 10px; font-family: var(--mono); font-size: 12.5px; }
textarea { font-family: var(--yazi); }
input:hover, select:hover, textarea:hover { border-color: var(--kenar-guclu); }
input:focus, select:focus, textarea:focus { border-color: var(--limon); box-shadow: 0 0 0 2px rgba(0, 255, 65, .12); outline: none; }
/* Kenar çubuğu */
.kabuk { grid-template-columns: 248px 1fr; }
.yan { width: 248px; background: var(--yan-zemin); border-right: 1px solid var(--cizgi); padding: 18px 14px; gap: 14px; overflow-y: auto; }
.marka { padding: 4px 6px 14px; border-bottom: 1px solid var(--cizgi); gap: 10px; align-items: center; }
.marka .limon { width: 34px; height: 34px; font-size: 18px; border-radius: 6px; background: #000; border: 1px solid var(--kenar-guclu); }
.marka-satir strong { font-family: var(--mono); font-size: 15px; font-weight: 700; color: var(--limon); letter-spacing: .04em;
  text-shadow: 0 0 12px rgba(0, 255, 65, .35); }
#marka-baslik::before { content: '>_ '; }
.marka small { font-family: var(--mono); font-size: 11px; color: var(--soluk); }
.marka-duzenle { color: var(--soluk); }
.yan nav { gap: 4px; counter-reset: nav; }
.nav-etiket { font-family: var(--mono); color: var(--silik); font-size: 10px; letter-spacing: .1em; margin: 12px 8px 2px; }
.yan nav a { justify-content: flex-start; background: transparent; border: 1px solid transparent; color: var(--soluk); border-radius: 6px;
  padding: 9px 11px; font-family: var(--mono); font-size: 12.5px; font-weight: 400; counter-increment: nav; }
.yan nav a::before { content: counter(nav, decimal-leading-zero); color: var(--silik); font-size: 11px; margin-right: 8px; }
.yan nav a:hover { background: var(--panel-2); color: var(--metin); border-color: var(--cizgi); padding-left: 11px; }
.yan nav a.secili { background: var(--vurgu-soluk); color: var(--limon); border-color: var(--kenar-guclu); box-shadow: inset 2px 0 0 var(--limon); font-weight: 600; }
.yan nav a.secili::before { color: var(--limon); }
.nav-kisayol { margin-left: auto; font-family: var(--mono); color: var(--soluk); background: var(--girdi); border-color: var(--cizgi); }
.yan .alt { border-top: 1px solid var(--cizgi); padding-top: 12px; gap: 6px; }
#mod-rozeti { align-self: flex-start; }
/* Üst çubuk: her görünümün başlık satırı yapışkan, ">_ 01 // BAŞLIK" */
main { padding: 0 var(--ana-pad) 48px; max-width: none; }
.gorunum > .kokpit-ust:first-child { position: sticky; top: 0; z-index: 20; background: rgba(6, 10, 7, .92); backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--cizgi); margin: 0 calc(-1 * var(--ana-pad)) 16px; padding: 12px var(--ana-pad); }
h1 { font-family: var(--mono); font-size: 14px; font-weight: 700; color: var(--limon); letter-spacing: .04em; text-transform: uppercase;
  text-shadow: 0 0 12px rgba(0, 255, 65, .35); margin: 0; }
h1::before { content: '>_ '; color: var(--limon-koyu); }
#gorunum-kokpit h1::before { content: '>_ 01 // '; }
#gorunum-gorevler h1::before { content: '>_ 02 // '; }
#gorunum-gozden-gecir h1::before { content: '>_ 03 // '; }
#gorunum-arama h1::before { content: '>_ 04 // '; }
#gorunum-graf h1::before { content: '>_ 05 // '; }
#gorunum-canli-hafiza h1::before { content: '>_ 06 // '; }
#gorunum-makbuzlar h1::before { content: '>_ 07 // '; }
#gorunum-hafiza h1::before { content: '>_ 08 // '; }
#gorunum-yedek h1::before { content: '>_ 09 // '; }
#gorunum-guncelleme h1::before { content: '>_ 10 // '; }
#gorunum-yardim h1::before { content: '>_ 11 // '; }
.yedek-durum-kutu { font-family: var(--mono); font-size: 12px; padding: 10px 12px; border: 1px solid var(--cizgi);
  border-radius: var(--yaricap); background: var(--girdi); color: var(--metin); margin-bottom: 14px; }
.yedek-durum-kutu.calisiyor { border-color: var(--limon); color: var(--limon); }
.yedek-durum-kutu.hata { border-color: var(--kirmizi); color: var(--kirmizi); }
.yedek-satir { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.yedek-haric { margin-top: 10px; font-size: 12px; color: var(--soluk); }
.yedek-haric code { font-family: var(--mono); font-size: 11px; color: var(--mavi); }
h2 { font-family: var(--mono); font-size: 12.5px; color: var(--limon); letter-spacing: .05em; }
.aciklama { color: var(--soluk); }
/* Kartlar, kutular */
.kart, .kokpit-bolum, .liste li, .hafiza-rehber, .yardim-kart, .gorev-detay, form.form, .onizleme, .sutun, .yardim-tablo, .graf-kutu {
  background: var(--panel); border: 1px solid var(--cizgi); border-radius: var(--yaricap); box-shadow: none; }
.kart { background: var(--panel); padding: 12px 14px; }
.kart .etiket, .kart .deger, .ust-bilgi, .makbuz-saat, .kaynak-etiket { font-family: var(--mono); }
.kart .etiket { color: var(--soluk); }
.kart .deger { color: var(--limon); font-size: 22px; }
.kart-bag:hover, .kart-bag:focus-visible { background: var(--panel-2); border-color: var(--kenar-guclu); transform: none; box-shadow: none; }
.kokpit-bolum:hover, .liste li:hover { border-color: var(--kenar-guclu); }
.liste li { background: var(--panel); }
.bolum-baslik { border-bottom: 1px solid var(--cizgi); }
.bolum-baslik a { color: var(--soluk); font-family: var(--mono); }
.bolum-baslik a:hover { color: var(--limon); }
.dikkat-kutu { background: var(--girdi); border: 1px solid var(--cizgi); border-radius: 6px; }
.dikkat-kutu:hover { border-color: var(--limon); transform: none; }
.rozet { font-family: var(--mono); border-radius: 4px; background: var(--vurgu-soluk); border: 1px solid var(--cizgi); color: var(--limon-koyu);
  text-transform: uppercase; font-size: 10px; letter-spacing: .04em; font-weight: 400; }
.rozet.iyi { color: var(--limon); border-color: var(--kenar-guclu); background: var(--vurgu-soluk); }
.rozet.uyari { color: var(--uyari); border-color: rgba(251, 191, 36, .35); background: rgba(251, 191, 36, .12); }
.rozet.kotu { color: var(--kirmizi); border-color: rgba(248, 113, 113, .35); background: rgba(248, 113, 113, .12); }
.doluluk-ic { background: var(--limon); box-shadow: 0 0 8px rgba(0, 255, 65, .5); }
.doluluk-ic.uyari { background: var(--uyari); box-shadow: none; }
.doluluk-ic.kotu { background: var(--kirmizi); box-shadow: none; }
.doluluk-cubuk { background: var(--girdi); border-color: var(--cizgi); }
.sutun h3, .yardim-kart h3, .yardim-tablo th, .makbuz-gun { font-family: var(--mono); }
.sutun h3 { color: var(--metin); }
.sutun.s-waiting { border-top-color: #a78bfa; }
.gorev { background: var(--girdi); border: 1px solid var(--cizgi); border-radius: 6px; }
.gorev:hover { border-color: var(--kenar-guclu); transform: none; box-shadow: none; }
.gorev-baslik { font-family: var(--yazi); }
.gorev-detay { border-color: var(--kenar-guclu); }
.sonuc.secili, .sonuc:hover, .sonuc:focus { border-color: var(--limon); background: var(--panel-2); transform: none; }
.yardim-tablo th { background: var(--panel-2); color: var(--limon); }
.yardim-tablo td, .yardim-tablo th { border-bottom-color: var(--cizgi); }
.md-okuma h1, .md-okuma h2 { color: var(--limon); text-shadow: none; font-family: var(--mono); }
.md-okuma h1::before { content: ''; }
.md-okuma h3, .md-okuma h4 { color: var(--limon-koyu); }
.md-okuma code, .yardim-kart code, .yardim-tablo code { background: var(--girdi); color: var(--mavi); border: 1px solid var(--cizgi); }
.md-okuma pre { background: #040705; border-color: var(--cizgi); }
.md-okuma blockquote { background: var(--girdi); border-left-color: var(--limon); }
.md-okuma th { background: var(--panel-2); color: var(--limon); }
.md-okuma .md-wiki { background: var(--vurgu-soluk); color: var(--limon); }
.md-okuma .md-bag { color: var(--mavi); }
.makbuz-gun, .makbuz-saat { color: var(--limon); }
.kaynak-etiket, button.kaynak-btn { background: var(--vurgu-soluk); border-color: var(--cizgi); color: var(--limon-koyu); }
mark.vurgu { background: rgba(0, 255, 65, .18); color: var(--limon); }
.graf-kutu.beyin { background: radial-gradient(ellipse 58% 64% at 50% 50%, rgba(0, 255, 65, .10) 0%, rgba(0, 255, 65, .04) 48%, transparent 78%); border-color: var(--cizgi); }
.graf-lejant .graf-filtre { background: var(--panel); font-family: var(--mono); border-color: var(--cizgi); }
.graf-lejant .graf-filtre.secili { background: var(--vurgu-soluk); border-color: var(--limon); color: var(--limon); }
#bildirim div { background: var(--panel); border: 1px solid var(--limon); font-family: var(--mono); font-size: 12.5px; border-radius: 6px; }
#bildirim div.hata { border-color: var(--kirmizi); color: var(--kirmizi); }
.kapandi { background: rgba(6, 10, 7, .96); font-family: var(--mono); color: var(--limon); }
.kilit .kart { border-color: var(--kenar-guclu); }
.sm-komut { background: var(--girdi); border-color: var(--cizgi); }
.sm-komut code { background: transparent; border: 0; color: var(--limon-koyu); }
.sm-kurulum { border-color: var(--kenar-guclu) !important; }
/* Dar ekran: kenar çubuğu üst menüye döner */
@media (max-width: 860px) {
  .kabuk { grid-template-columns: 1fr; }
  .yan { position: static; width: auto; height: auto; border-right: 0; border-bottom: 1px solid var(--cizgi); overflow: visible; }
  .yan nav { flex-direction: row; flex-wrap: wrap; }
  .nav-etiket { display: none; }
  .yan .alt { flex-direction: row; flex-wrap: wrap; align-items: center; }
}
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }
@media (max-width: 1100px) { .graf-ikili { grid-template-columns: 1fr; } #graf-icerik { max-height: 50vh; } }
@media (max-width: 960px) { .kokpit-ikili { grid-template-columns: 1fr; } }
@media (max-width: 760px) { .kabuk { grid-template-columns: 1fr; } .yan { position: static; height: auto; width: auto; } main { padding: 18px 14px 40px; } .ikili { grid-template-columns: 1fr; } .kokpit-arama input { width: 150px; } }
"""

APP_JS = r"""
'use strict';
(function () {
  const meta = function (name) { const node = document.querySelector('meta[name="' + name + '"]'); return node ? node.content : ''; };
  const CSRF = meta('serobeyinn-csrf');
  const SALT_OKUNUR = meta('serobeyinn-salt-okunur') === '1';
  const DURUM = { inbox: 'Gelen', active: 'Aktif', waiting: 'Bekliyor', blocked: 'Engellendi', done: 'Bitti', cancelled: 'İptal' };
  const DURUM_ACIKLAMA = {
    inbox: 'Yeni eklenen, henüz başlanmamış işler',
    active: 'Şu an üzerinde çalışılan işler',
    waiting: 'Bir yanıt, onay veya koşul bekleyenler',
    blocked: 'Önünde hata veya engel olan işler',
    done: 'Tamamlanmış işler',
    cancelled: 'Vazgeçilen veya kapatılan işler'
  };
  const TUR = { task: 'görev', note: 'not', receipt: 'receipt', inference: 'çıkarım', preference: 'tercih' };
  // The statuses `serobeyinn.py doctor` reports, and those of `serobeyinn.py sync`.
  const DOKTOR = { observed_metadata: ['Sağlıklı', 'iyi'], pending: ['İşlenmemiş hook olayı var', 'uyari'],
    never_seen: ['Hook henüz çalışmadı', 'uyari'], needs_attention: ['Dikkat gerekiyor', 'kotu'] };
  const ESITLEME = { succeeded: 'tamamlandı', degraded: 'uyarılarla tamamlandı', conflict: 'çakışma var' };
  const HAFIZA = { within_limit: 'Sınır içinde', limit_off: 'Sınır kapalı', planned: 'Taşınacak', needs_rewrite: 'Elle kısaltılmalı',
    needs_attention: 'Dikkat', compacted: 'Taşındı', ok: 'Sağlıklı', dry_run: 'Önizleme', conflict: 'Başka bir işlem sürüyor' };
  if (!CSRF) { return; }

  function el(tag, props) {
    const node = document.createElement(tag);
    Object.entries(props || {}).forEach(function (pair) {
      const key = pair[0], value = pair[1];
      if (value === undefined || value === null) { return; }
      if (key === 'text') { node.textContent = String(value); }
      else if (key === 'class') { node.className = value; }
      else if (key in node) { node[key] = value; }
      else { node.setAttribute(key, String(value)); }
    });
    for (let i = 2; i < arguments.length; i += 1) {
      const child = arguments[i];
      if (child === null || child === undefined || child === false) { continue; }
      (Array.isArray(child) ? child : [child]).forEach(function (one) {
        if (one === null || one === undefined || one === false) { return; }
        node.append(one instanceof Node ? one : document.createTextNode(String(one)));
      });
    }
    return node;
  }
  function bosalt(node) { while (node.firstChild) { node.removeChild(node.firstChild); } return node; }
  function $(id) { return document.getElementById(id); }
  function zaman(value) {
    if (!value) { return ''; }
    const date = new Date(value);
    return isNaN(date) ? String(value) : date.toLocaleString('tr-TR', { dateStyle: 'medium', timeStyle: 'short' });
  }
  function bildir(text, hata) {
    const item = el('div', { class: hata ? 'hata' : '', role: hata ? 'alert' : 'status', text: text });
    $('bildirim').append(item);
    setTimeout(function () { item.remove(); }, hata ? 7000 : 3500);
  }

  async function api(path, body) {
    const options = { method: body === undefined ? 'GET' : 'POST', credentials: 'same-origin', headers: { Accept: 'application/json' } };
    if (body !== undefined) {
      options.headers['Content-Type'] = 'application/json';
      options.headers['X-SeroBeyinn-CSRF'] = CSRF;
      options.body = JSON.stringify(body);
    }
    const response = await fetch(path, options);
    let data = null;
    try { data = await response.json(); } catch (error) { data = null; }
    if (response.status === 401) { window.location.replace('/'); }
    if (!response.ok) { throw new Error((data && data.mesaj) || ('HTTP ' + response.status)); }
    return data;
  }

  // --- kokpit -----------------------------------------------------------
  let sonKokpitYukleme = 0;
  function kart(etiket, deger, rozet, hedef, altNot) {
    const icerik = [el('div', { class: 'etiket', text: etiket }), el('div', { class: 'deger', text: deger })];
    if (rozet) { icerik.push(el('div', {}, rozet)); }
    if (altNot) { icerik.push(el('div', { class: 'alt-not', text: altNot })); }
    if (hedef) { return el.apply(null, ['a', { class: 'kart kart-bag', href: hedef }].concat(icerik)); }
    return el.apply(null, ['div', { class: 'kart' }].concat(icerik));
  }
  function odakGorevSatiri(g, durumlar) {
    const secim = durumSecici(g.durum, durumlar);
    secim.addEventListener('change', async function () {
      secim.disabled = true;
      try {
        await api('/api/gorev/durum', { id: g.id, revizyon: g.revizyon, durum: secim.value });
        bildir('Görev güncellendi: ' + g.baslik);
      } catch (error) { bildir('Güncellenemedi: ' + error.message, true); }
      kokpit();
    });
    const bilgi = el('div', { class: 'ust-bilgi' },
      el('span', { class: 'rozet ' + (g.durum === 'blocked' ? 'kotu' : (g.durum === 'active' ? 'uyari' : '')), text: DURUM[g.durum] || g.durum }));
    if (g.proje) { bilgi.append(el('span', { text: '#' + g.proje })); }
    if (g.sorumlu) { bilgi.append(el('span', { text: '@' + g.sorumlu })); }
    if (g.bitis) { bilgi.append(el('span', { text: 'bitiş ' + String(g.bitis).slice(0, 10) })); }
    return el('li', { class: 'odak-satir', title: g.kaynak || '' },
      el('div', { class: 'odak-bilgi' }, el('strong', { text: g.baslik }), bilgi),
      secim);
  }
  async function kokpitHizliGorev(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const girdi = form.querySelector('input[name="baslik"]');
    const baslik = girdi.value.trim();
    if (!baslik) { return; }
    const dugme = form.querySelector('button');
    dugme.disabled = true;
    try {
      const sonuc = await api('/api/gorev', { baslik: baslik, sorumlu: 'ben', proje: '', durum: 'inbox', aciklama: '' });
      bildir('Görev oluşturuldu: ' + sonuc.gorev.baslik);
      girdi.value = '';
      kokpit();
    } catch (error) { bildir('Görev oluşturulamadı: ' + error.message, true); }
    dugme.disabled = SALT_OKUNUR;
  }
  function kokpitAramaGit(event) {
    event.preventDefault();
    const sorgu = $('kokpit-arama-sorgu').value.trim();
    if (sorgu.length < 2) { bildir('Arama için en az iki harf yaz.', true); return; }
    $('arama-sorgu').value = sorgu;
    window.location.hash = '#arama';
    ara({ preventDefault: function () {} });
  }
  async function kokpit() {
    const istek = ++sonKokpitYukleme;
    const alan = bosalt($('kokpit-kartlar'));
    alan.append(el('p', { class: 'bos', text: 'Yükleniyor…' }));
    const sonuclar = await Promise.allSettled([
      api('/api/doktor'), api('/api/gorevler'), api('/api/makbuzlar'),
      api('/api/hafiza'), api('/api/gozden-gecir'), api('/api/graf')
    ]);
    if (istek !== sonKokpitYukleme) { return; }
    bosalt(alan);

    // 1) Sistem sağlığı kartı
    if (sonuclar[0].status === 'fulfilled') {
      const d = sonuclar[0].value;
      const durum = DOKTOR[d.durum] || [d.durum || 'Bilinmiyor', 'uyari'];
      const bekleyen = d.bekleyen_olay ?? 0;
      const gizli = d.ayiklanan_gizli ?? 0;
      alan.append(kart('Sistem Sağlığı', durum[0],
        el('span', { class: 'rozet ' + durum[1], text: bekleyen ? bekleyen + ' bekleyen olay' : 'Olay kuyruğu temiz' }),
        '#gozden-gecir', gizli + ' gizli bilgi korundu'));
    } else {
      alan.append(kart('Sistem Sağlığı', 'Okunamadı', el('span', { class: 'rozet kotu', text: sonuclar[0].reason.message }), '#gozden-gecir'));
    }

    // 2) Açık görevler kartı + odak görev listesi
    const odakListe = bosalt($('kokpit-odak-gorevler'));
    if (sonuclar[1].status === 'fulfilled') {
      const veri = sonuclar[1].value;
      const sayim = {};
      veri.gorevler.forEach(function (g) { sayim[g.durum] = (sayim[g.durum] || 0) + 1; });
      const acik = (sayim.inbox || 0) + (sayim.active || 0) + (sayim.waiting || 0) + (sayim.blocked || 0);
      const aktifSayi = sayim.active || 0, engelSayi = sayim.blocked || 0;
      alan.append(kart('Açık Görevler', String(acik),
        el('span', { class: 'rozet ' + (engelSayi ? 'kotu' : (aktifSayi ? 'uyari' : 'iyi')), text: aktifSayi + ' aktif · ' + engelSayi + ' engelli' }),
        '#gorevler', (sayim.inbox || 0) + ' gelen · ' + (sayim.waiting || 0) + ' bekliyor'));
      const oncelikSira = { blocked: 0, active: 1, inbox: 2, waiting: 3 };
      const odak = veri.gorevler
        .filter(function (g) { return g.durum in oncelikSira; })
        .sort(function (a, b) { return oncelikSira[a.durum] - oncelikSira[b.durum]; })
        .slice(0, 6);
      if (!odak.length) {
        odakListe.append(el('li', { class: 'bos', text: 'Açık görev yok. Yukarıdan hızlıca ekleyebilirsin.' }));
      } else {
        odak.forEach(function (g) { odakListe.append(odakGorevSatiri(g, veri.durumlar)); });
      }
    } else {
      odakListe.append(el('li', { class: 'bos', text: sonuclar[1].reason.message }));
    }

    // 3) Hafıza kartı + doluluk çubukları
    const hafizaListe = bosalt($('kokpit-hafiza-liste'));
    const hafizaAlt = bosalt($('kokpit-hafiza-alt'));
    if (sonuclar[3].status === 'fulfilled') {
      const h = sonuclar[3].value;
      const dosyalar = h.dosyalar || [];
      const asanSayi = dosyalar.filter(function (f) { return f.durum === 'planned' || f.durum === 'needs_rewrite' || f.durum === 'needs_attention'; }).length;
      alan.append(kart('Hafıza', asanSayi ? asanSayi + ' dosya dolu' : 'Sınır içinde',
        el('span', { class: 'rozet ' + (asanSayi ? 'uyari' : 'iyi'), text: HAFIZA[h.durum] || h.durum || 'tamam' }),
        '#hafiza', dosyalar.length + ' izlenen dosya'));
      if (!dosyalar.length) {
        hafizaListe.append(el('li', { class: 'bos', text: 'Sınırı olan hafıza dosyası yok.' }));
      } else {
        dosyalar.forEach(function (f) {
          const oran = f.sinir ? Math.round(((f.karakter || 0) / f.sinir) * 100) : 0;
          const olcu = el('meter', { min: 0, max: f.sinir || 1, value: Math.min(f.karakter || 0, f.sinir || 1) });
          hafizaListe.append(el('li', {},
            el('div', { class: 'odak-satir' },
              el('strong', { text: f.ad }),
              el('span', { class: 'rozet ' + (oran >= 90 ? 'uyari' : 'iyi'), text: (f.sinir ? '%' + oran : 'sınırsız') })),
            el('div', { class: 'ust-bilgi' },
              el('span', { text: (f.karakter ?? 0) + ' / ' + (f.sinir || 'sınırsız') + ' karakter' }),
              el('span', { text: HAFIZA[f.durum] || f.durum || '' })),
            olcu));
        });
      }
      if (asanSayi && !SALT_OKUNUR) {
        const sikistirBtn = el('button', { type: 'button', text: 'Hafızayı sıkıştır' });
        sikistirBtn.addEventListener('click', async function () {
          await sikistir();
          kokpit();
        });
        hafizaAlt.append(el('span', { class: 'alt-not', text: 'Eski girdiler silinmeden arşive taşınır.' }), sikistirBtn);
      }
    } else if (sonuclar[0].status === 'fulfilled') {
      const asan = (sonuclar[0].value.hafiza && sonuclar[0].value.hafiza.asan) || [];
      alan.append(kart('Hafıza', asan.length ? asan.length + ' dosya dolu' : 'Sınır içinde',
        el('span', { class: 'rozet ' + (asan.length ? 'uyari' : 'iyi'), text: asan.join(', ') || 'tamam' }), '#hafiza'));
      hafizaListe.append(el('li', { class: 'bos', text: sonuclar[3].reason.message }));
    }

    // 4) Dikkat bekleyenler (Triage) kartı + kutular
    const dikkatAlan = bosalt($('kokpit-dikkat'));
    if (sonuclar[4].status === 'fulfilled') {
      const r = sonuclar[4].value;
      const gelenSayi = (r.inbox && r.inbox.count) || 0;
      const bayatKonu = (r.bayat_konular || []).length;
      const bayatGorev = (r.gorevler && r.gorevler.stale_count) || 0;
      const taslakSayi = (r.taslaklar || []).length;
      const toplamDikkat = gelenSayi + bayatKonu + bayatGorev + taslakSayi;
      alan.append(kart('Gözden Geçir', String(toplamDikkat),
        el('span', { class: 'rozet ' + (toplamDikkat ? 'uyari' : 'iyi'), text: toplamDikkat ? 'Bakım bekliyor' : 'Her şey güncel' }),
        '#gozden-gecir', bayatKonu + ' bayat konu · ' + taslakSayi + ' taslak'));
      const kalemler = [
        ['Gelen kutusu', gelenSayi],
        ['Bayat konular', bayatKonu],
        ['Bayat görevler', bayatGorev],
        ['Taslak notlar', taslakSayi]
      ];
      kalemler.forEach(function (pair) {
        dikkatAlan.append(el('a', { class: 'dikkat-kutu', href: '#gozden-gecir' },
          el('span', { text: pair[0] }),
          el('span', { class: 'sayi rozet ' + (pair[1] ? 'uyari' : 'iyi'), text: String(pair[1]) })));
      });
    } else {
      dikkatAlan.append(el('p', { class: 'bos', text: sonuclar[4].reason.message }));
    }

    // 5) Beyin Haritası özet kartı
    if (sonuclar[5].status === 'fulfilled') {
      const g = sonuclar[5].value;
      alan.append(kart('Beyin Haritası', (g.dugumler || []).length + ' not',
        el('span', { class: 'rozet', text: (g.kenarlar || []).length + ' bağlantı' }),
        '#graf', 'Haritayı aç'));
    }

    // Son kayıtlar (Receipt'ler)
    const liste = bosalt($('kokpit-makbuzlar'));
    if (sonuclar[2].status === 'fulfilled') {
      const items = sonuclar[2].value.makbuzlar.slice(0, 5);
      if (!items.length) { liste.append(el('li', { class: 'bos', text: 'Son ' + sonuclar[2].value.gun + ' günde kayıt yok.' })); }
      items.forEach(function (m) { liste.append(makbuzSatiri(m)); });
    } else {
      liste.append(el('li', { class: 'bos', text: sonuclar[2].reason.message }));
    }

    $('kokpit-zaman').textContent = 'Son güncelleme: ' + new Date().toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' });
  }

  // --- görevler ---------------------------------------------------------
  let gorevVerisi = null;
  let gorevKapaliGoster = false;
  let suruklenenGorev = null;
  let sonGorevDetay = 0;

  function durumSecici(secili, durumlar) {
    const secim = el('select', { 'aria-label': 'Durum', disabled: SALT_OKUNUR });
    durumlar.forEach(function (d) { secim.append(el('option', { value: d, text: DURUM[d] || d, selected: d === secili })); });
    return secim;
  }
  async function gorevDurumDegistir(g, yeniDurum) {
    if (!g || g.durum === yeniDurum) { return; }
    try {
      await api('/api/gorev/durum', { id: g.id, revizyon: g.revizyon, durum: yeniDurum });
      bildir('Görev taşındı (' + (DURUM[yeniDurum] || yeniDurum) + '): ' + g.baslik);
    } catch (error) { bildir('Güncellenemedi: ' + error.message, true); }
    gorevler();
  }
  async function gorevDetayAc(g) {
    const istek = ++sonGorevDetay;
    const kutu = $('gorev-detay');
    kutu.hidden = false;
    $('gorev-detay-baslik').textContent = g.baslik;
    $('gorev-detay-meta').textContent = (DURUM[g.durum] || g.durum) +
      (g.proje ? ' · #' + g.proje : '') + (g.sorumlu ? ' · @' + g.sorumlu : '') +
      (g.kaynak ? ' · ' + g.kaynak : '');
    $('gorev-detay-metin').textContent = 'Yükleniyor…';
    try {
      const kayit = await api('/api/kayit?id=' + encodeURIComponent(g.id));
      if (istek !== sonGorevDetay) { return; }
      $('gorev-detay-metin').textContent = kayit.metin + (kayit.kisaltildi ? '\n\n[Kısaltıldı]' : '');
    } catch (error) {
      if (istek === sonGorevDetay) { $('gorev-detay-metin').textContent = error.message; }
    }
  }
  function gorevKarti(g, durumlar) {
    const secim = durumSecici(g.durum, durumlar);
    secim.addEventListener('change', function () {
      secim.disabled = true;
      gorevDurumDegistir(g, secim.value);
    });
    const baslikBtn = el('button', { type: 'button', class: 'gorev-baslik', text: g.baslik });
    baslikBtn.addEventListener('click', function () { gorevDetayAc(g); });
    const bugun = new Date().toISOString().slice(0, 10);
    const bilgi = el('div', { class: 'ust-bilgi' });
    if (g.proje) { bilgi.append(el('span', { class: 'rozet', text: '#' + g.proje, title: g.proje })); }
    if (g.sorumlu) { bilgi.append(el('span', { text: '@' + g.sorumlu })); }
    if (g.bitis) {
      const gun = String(g.bitis).slice(0, 10);
      const gecikmis = gun < bugun && g.durum !== 'done' && g.durum !== 'cancelled';
      bilgi.append(el('span', { class: gecikmis ? 'rozet kotu' : '', text: (gecikmis ? 'gecikti ' : 'bitiş ') + gun }));
    }
    if (g.oncelik) { bilgi.append(el('span', { class: 'rozet uyari', text: 'öncelik ' + g.oncelik })); }
    if (g.kati) { bilgi.append(el('span', { class: 'rozet', text: 'kanıtlı kapanış' })); }
    const ozetMetin = (g.ozet || '').trim();
    const ozetGoster = ozetMetin && ozetMetin.toLowerCase() !== g.baslik.trim().toLowerCase();
    const kart = el('div', { class: 'gorev', title: g.kaynak || '', draggable: !SALT_OKUNUR },
      baslikBtn,
      ozetGoster ? el('div', { class: 'gorev-ozet', text: ozetMetin }) : null,
      bilgi,
      el('div', { class: 'gorev-alt' }, secim));
    if (!SALT_OKUNUR) {
      kart.addEventListener('dragstart', function (olay) {
        suruklenenGorev = g;
        kart.classList.add('surukleniyor');
        if (olay.dataTransfer) { olay.dataTransfer.effectAllowed = 'move'; olay.dataTransfer.setData('text/plain', g.id); }
      });
      kart.addEventListener('dragend', function () {
        suruklenenGorev = null;
        kart.classList.remove('surukleniyor');
        document.querySelectorAll('.sutun.hedef').forEach(function (s) { s.classList.remove('hedef'); });
      });
    }
    return kart;
  }
  function panoyuCiz() {
    if (!gorevVerisi) { return; }
    const projeFiltre = $('proje-filtre').value;
    const sorumluFiltre = $('sorumlu-filtre').value;
    const arama = $('gorev-ara').value.trim().toLocaleLowerCase('tr-TR');
    const pano = bosalt($('gorev-pano'));
    const gorunenDurumlar = gorevKapaliGoster
      ? gorevVerisi.durumlar
      : gorevVerisi.durumlar.filter(function (d) { return d !== 'done' && d !== 'cancelled'; });
    const sayim = {};
    gorevVerisi.gorevler.forEach(function (g) { sayim[g.durum] = (sayim[g.durum] || 0) + 1; });
    const kapaliSayi = (sayim.done || 0) + (sayim.cancelled || 0);
    const acikSayi = gorevVerisi.gorevler.length - kapaliSayi;
    $('gorev-kapali-goster').textContent = gorevKapaliGoster
      ? 'Kapalıları gizle (' + kapaliSayi + ')'
      : 'Kapalıları göster (' + kapaliSayi + ')';
    const ozetSerit = bosalt($('gorev-ozet'));
    ozetSerit.append(
      el('span', { class: 'rozet', text: acikSayi + ' açık' }),
      el('span', { class: 'rozet uyari', text: (sayim.active || 0) + ' aktif' }),
      el('span', { class: 'rozet ' + ((sayim.blocked || 0) ? 'kotu' : ''), text: (sayim.blocked || 0) + ' engelli' }),
      el('span', { class: 'rozet iyi', text: (sayim.done || 0) + ' bitti' })
    );
    gorunenDurumlar.forEach(function (d) {
      const kartlar = gorevVerisi.gorevler.filter(function (g) {
        if (g.durum !== d) { return false; }
        if (projeFiltre && g.proje !== projeFiltre) { return false; }
        if (sorumluFiltre && g.sorumlu !== sorumluFiltre) { return false; }
        if (arama) {
          const metin = [g.baslik, g.proje, g.sorumlu, g.ozet].filter(Boolean).join(' ').toLocaleLowerCase('tr-TR');
          if (!metin.includes(arama)) { return false; }
        }
        return true;
      });
      const sutun = el('div', { class: 'sutun s-' + d, 'data-durum': d },
        el('h3', {}, el('span', { text: DURUM[d] || d }), el('span', { class: 'rozet', text: String(kartlar.length) })),
        DURUM_ACIKLAMA[d] ? el('p', { class: 'sutun-aciklama', text: DURUM_ACIKLAMA[d] }) : null);
      if (!SALT_OKUNUR) {
        sutun.addEventListener('dragover', function (olay) {
          if (!suruklenenGorev || suruklenenGorev.durum === d) { return; }
          olay.preventDefault();
          sutun.classList.add('hedef');
        });
        sutun.addEventListener('dragleave', function () { sutun.classList.remove('hedef'); });
        sutun.addEventListener('drop', function (olay) {
          olay.preventDefault();
          sutun.classList.remove('hedef');
          if (suruklenenGorev && suruklenenGorev.durum !== d) {
            const hedefGorev = suruklenenGorev;
            suruklenenGorev = null;
            gorevDurumDegistir(hedefGorev, d);
          }
        });
      }
      if (!kartlar.length) {
        sutun.append(el('div', { class: 'bos-sutun', text: 'Görev yok' }));
      } else {
        kartlar.forEach(function (g) { sutun.append(gorevKarti(g, gorevVerisi.durumlar)); });
      }
      pano.append(sutun);
    });
  }
  async function gorevler() {
    try { gorevVerisi = await api('/api/gorevler'); }
    catch (error) { bosalt($('gorev-pano')).append(el('p', { class: 'bos', text: error.message })); return; }
    const projeler = Array.from(new Set(gorevVerisi.gorevler.map(function (g) { return g.proje; }).filter(Boolean))).sort();
    const filtre = $('proje-filtre'); const onceki = filtre.value;
    bosalt(filtre).append(el('option', { value: '', text: 'Tüm projeler' }));
    projeler.forEach(function (p) { filtre.append(el('option', { value: p, text: p, selected: p === onceki })); });
    const sorumlular = Array.from(new Set(gorevVerisi.gorevler.map(function (g) { return g.sorumlu; }).filter(Boolean))).sort();
    const sFiltre = $('sorumlu-filtre'); const sOnceki = sFiltre.value;
    bosalt(sFiltre).append(el('option', { value: '', text: 'Tüm sorumlular' }));
    sorumlular.forEach(function (s) { sFiltre.append(el('option', { value: s, text: '@' + s, selected: s === sOnceki })); });
    const liste = bosalt($('proje-onerileri'));
    const projeOnerileri = Array.from(new Set((gorevVerisi.projeler || []).concat(projeler))).sort();
    projeOnerileri.forEach(function (p) { liste.append(el('option', { value: p })); });
    const yeniDurum = $('yeni-durum');
    if (!yeniDurum.options.length) {
      gorevVerisi.durumlar.forEach(function (d) { yeniDurum.append(el('option', { value: d, text: DURUM[d] || d, selected: d === 'inbox' })); });
    }
    const not = [];
    if (gorevVerisi.eski) { not.push(gorevVerisi.eski + ' görev dosyası dizinden sonra değişti; Eşitle ile güncelle.'); }
    if (gorevVerisi.kisaltildi) { not.push('İlk ' + gorevVerisi.gorevler.length + ' görev gösteriliyor (toplam ' + gorevVerisi.toplam + ').'); }
    $('gorev-notu').textContent = not.join(' ');
    panoyuCiz();
  }
  async function gorevOlustur(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const veri = { baslik: form.baslik.value, aciklama: form.aciklama.value, sorumlu: form.sorumlu.value,
      proje: form.proje.value, durum: form.durum.value };
    form.querySelector('button').disabled = true;
    try {
      const sonuc = await api('/api/gorev', veri);
      bildir('Görev oluşturuldu: ' + sonuc.gorev.baslik);
      form.baslik.value = ''; form.aciklama.value = '';
      gorevler();
    } catch (error) { bildir('Görev oluşturulamadı: ' + error.message, true); }
    form.querySelector('button').disabled = false;
  }

  // --- arama ------------------------------------------------------------
  let sonAramaOnizleme = 0;
  function vurguluMetin(metin, sorgu) {
    const kap = el('div', { class: 'arama-ozet ozet' });
    const yazi = String(metin || '');
    const kelimeler = Array.from(new Set(String(sorgu || '').split(/\s+/).filter(function (w) { return w.length >= 2; })));
    if (!kelimeler.length || !yazi) { kap.textContent = yazi; return kap; }
    const kacan = kelimeler.map(function (w) { return w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|');
    const re = new RegExp('(' + kacan + ')', 'gi');
    yazi.split(re).forEach(function (parca, idx) {
      if (!parca) { return; }
      kap.append(idx % 2 === 1 ? el('mark', { class: 'vurgu', text: parca }) : document.createTextNode(parca));
    });
    return kap;
  }
  async function ara(event) {
    event.preventDefault();
    const sorgu = $('arama-sorgu').value.trim();
    const liste = bosalt($('arama-sonuclari'));
    const durum = $('arama-durum');
    if (sorgu.length < 2) {
      durum.textContent = '';
      liste.append(el('li', { class: 'bos', text: 'Aramak için en az iki harf yaz.' }));
      return;
    }
    durum.textContent = 'Aranıyor…';
    try {
      const veri = await api('/api/ara?q=' + encodeURIComponent(sorgu));
      durum.textContent = veri.sonuclar.length + ' sonuç bulundu';
      if (!veri.sonuclar.length) {
        liste.append(el('li', { class: 'bos', text: '"' + sorgu + '" için sonuç bulunamadı.' }));
        return;
      }
      veri.sonuclar.forEach(function (s) {
        const bilgi = el('div', { class: 'ust-bilgi' },
          el('span', { class: 'rozet', text: TUR[s.tur] || s.tur || 'not' }));
        if (s.durum) { bilgi.append(el('span', { class: 'rozet', text: DURUM[s.durum] || s.durum })); }
        if (s.kaynak) { bilgi.append(el('span', { text: s.kaynak })); }
        const satir = el('li', { class: 'sonuc', tabIndex: 0 },
          el('strong', { text: s.baslik }),
          bilgi,
          vurguluMetin(s.ozet, sorgu));
        const ac = function () {
          liste.querySelectorAll('.sonuc.secili').forEach(function (n) { n.classList.remove('secili'); });
          satir.classList.add('secili');
          onizle(s.id);
        };
        satir.addEventListener('click', ac);
        satir.addEventListener('keydown', function (e) { if (e.key === 'Enter') { ac(); } });
        liste.append(satir);
      });
    } catch (error) {
      durum.textContent = '';
      liste.append(el('li', { class: 'bos', text: error.message }));
    }
  }
  function mdSatir(metin) {
    const frag = document.createDocumentFragment();
    const re = /(`[^`\n]+`|\*\*[^*\n]+\*\*|\*[^*\n]+\*|\[\[[^\]\n]+\]\]|\[[^\]\n]+\]\([^)\n]+\))/g;
    let son = 0, m;
    while ((m = re.exec(metin)) !== null) {
      if (m.index > son) { frag.append(document.createTextNode(metin.slice(son, m.index))); }
      const parca = m[0];
      if (parca.startsWith('`')) { frag.append(el('code', { text: parca.slice(1, -1) })); }
      else if (parca.startsWith('**')) { frag.append(el('strong', { text: parca.slice(2, -2) })); }
      else if (parca.startsWith('*')) { frag.append(el('em', { text: parca.slice(1, -1) })); }
      else if (parca.startsWith('[[')) {
        const ic = parca.slice(2, -2);
        const etiket = ic.includes('|') ? ic.split('|').slice(1).join('|') : ic;
        frag.append(el('span', { class: 'md-wiki', text: etiket.trim() }));
      } else {
        const ayir = parca.indexOf('](');
        frag.append(el('span', { class: 'md-bag', text: parca.slice(1, ayir) }));
      }
      son = m.index + parca.length;
    }
    if (son < metin.length) { frag.append(document.createTextNode(metin.slice(son))); }
    return frag;
  }

  function mdCiz(hedef, metin) {
    bosalt(hedef);
    let kaynak = String(metin || '').replace(/\r\n/g, '\n');
    if (kaynak.startsWith('---\n')) {
      const bitis = kaynak.indexOf('\n---\n', 4);
      if (bitis !== -1) { kaynak = kaynak.slice(bitis + 5); }
    }
    const satirlar = kaynak.split('\n');
    let i = 0;
    while (i < satirlar.length) {
      const s = satirlar[i];
      if (!s.trim()) { i += 1; continue; }
      if (s.trim().startsWith('```')) {
        const kod = [];
        i += 1;
        while (i < satirlar.length && !satirlar[i].trim().startsWith('```')) { kod.push(satirlar[i]); i += 1; }
        if (i < satirlar.length) { i += 1; }
        hedef.append(el('pre', {}, el('code', { text: kod.join('\n') })));
        continue;
      }
      const baslik = s.match(/^(#{1,4})\s+(.*)$/);
      if (baslik) {
        hedef.append(el('h' + baslik[1].length, {}, mdSatir(baslik[2].trim())));
        i += 1; continue;
      }
      if (/^(\*\s*\*\s*\*|-\s*-\s*-|_\s*_\s*_)\s*$/.test(s.trim())) {
        hedef.append(el('hr'));
        i += 1; continue;
      }
      if (s.trim().startsWith('>')) {
        const alinti = [];
        while (i < satirlar.length && satirlar[i].trim().startsWith('>')) {
          alinti.push(satirlar[i].replace(/^\s*>\s?/, ''));
          i += 1;
        }
        hedef.append(el('blockquote', {}, mdSatir(alinti.join(' '))));
        continue;
      }
      if (s.includes('|') && i + 1 < satirlar.length && /^\s*\|?[\s:-]+\|[\s|:-]*$/.test(satirlar[i + 1])) {
        const hucre = function (sat) { return sat.trim().replace(/^\||\|$/g, '').split('|').map(function (c) { return c.trim(); }); };
        const bas = hucre(s);
        const thead = el('thead', {}, el('tr', {}, ...bas.map(function (c) { return el('th', {}, mdSatir(c)); })));
        const tbody = el('tbody');
        i += 2;
        while (i < satirlar.length && satirlar[i].includes('|') && satirlar[i].trim()) {
          const vals = hucre(satirlar[i]);
          tbody.append(el('tr', {}, ...vals.map(function (c) { return el('td', {}, mdSatir(c)); })));
          i += 1;
        }
        hedef.append(el('table', {}, thead, tbody));
        continue;
      }
      if (/^\s*[-*+]\s+/.test(s)) {
        const ul = el('ul');
        while (i < satirlar.length && /^\s*[-*+]\s+/.test(satirlar[i])) {
          let ic = satirlar[i].replace(/^\s*[-*+]\s+/, '');
          if (ic.startsWith('[x] ') || ic.startsWith('[X] ')) { ic = '☑ ' + ic.slice(4); }
          else if (ic.startsWith('[ ] ')) { ic = '☐ ' + ic.slice(4); }
          ul.append(el('li', {}, mdSatir(ic)));
          i += 1;
        }
        hedef.append(ul);
        continue;
      }
      if (/^\s*\d+\.\s+/.test(s)) {
        const ol = el('ol');
        while (i < satirlar.length && /^\s*\d+\.\s+/.test(satirlar[i])) {
          ol.append(el('li', {}, mdSatir(satirlar[i].replace(/^\s*\d+\.\s+/, ''))));
          i += 1;
        }
        hedef.append(ol);
        continue;
      }
      const para = [];
      while (i < satirlar.length && satirlar[i].trim() && !/^(#{1,4}\s|```|\s*[-*+]\s|\s*\d+\.\s|\s*>)/.test(satirlar[i])) {
        para.push(satirlar[i].trim());
        i += 1;
      }
      hedef.append(el('p', {}, mdSatir(para.join(' '))));
    }
    if (!hedef.firstChild) { hedef.append(el('p', { class: 'bos', text: '(boş not)' })); }
  }

  async function onizle(id) {
    const istek = ++sonAramaOnizleme;
    const alan = $('onizleme'); const baslik = $('onizleme-baslik'); const metaAlan = $('onizleme-meta');
    bosalt(alan).append(el('p', { class: 'bos', text: 'Yükleniyor…' }));
    try {
      const kayit = await api('/api/kayit?id=' + encodeURIComponent(id));
      if (istek !== sonAramaOnizleme) { return; }
      baslik.textContent = kayit.baslik;
      metaAlan.textContent = (TUR[kayit.tur] || kayit.tur || 'not') + (kayit.kaynak ? ' · ' + kayit.kaynak : '');
      mdCiz(alan, kayit.metin + (kayit.kisaltildi ? '\n\n*[Kısaltıldı]*' : ''));
    } catch (error) {
      if (istek !== sonAramaOnizleme) { return; }
      baslik.textContent = 'Önizleme';
      metaAlan.textContent = '';
      bosalt(alan).append(el('p', { class: 'bos', text: error.message }));
    }
  }

  // --- işlem kayıtları (receipts) -----------------------------------------
  let makbuzVerisi = null;
  function makbuzGunu(iso) {
    if (!iso) { return 'Tarihsiz'; }
    const d = new Date(iso);
    if (isNaN(d)) { return String(iso).slice(0, 10); }
    const bugun = new Date();
    const dun = new Date(bugun.getFullYear(), bugun.getMonth(), bugun.getDate() - 1);
    const ayniGun = function (a, b) {
      return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
    };
    if (ayniGun(d, bugun)) { return 'Bugün'; }
    if (ayniGun(d, dun)) { return 'Dün'; }
    return d.toLocaleDateString('tr-TR', { dateStyle: 'medium' });
  }
  function makbuzSaati(iso) {
    if (!iso) { return ''; }
    const d = new Date(iso);
    return isNaN(d) ? String(iso) : d.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' });
  }
  function makbuzSatiri(m, sadeceSaat) {
    const ust = el('div', { class: 'makbuz-ust' },
      el('span', { class: 'makbuz-saat', text: sadeceSaat ? makbuzSaati(m.zaman) : zaman(m.zaman) }));
    const gizli = m.gizlenen || {};
    if (gizli.private) { ust.append(el('span', { class: 'rozet uyari', text: gizli.private + ' gizli kaynak saklandı' })); }
    const kaynakAlan = el('div', { class: 'makbuz-kaynaklar' });
    (m.kaynaklar || []).slice(0, 8).forEach(function (k) { kaynakAlan.append(el('span', { class: 'kaynak-etiket', text: k })); });
    if ((m.kaynaklar || []).length > 8) {
      kaynakAlan.append(el('span', { class: 'rozet', text: '+' + (m.kaynaklar.length - 8) + ' kaynak daha' }));
    }
    const ozet = el('div', { class: m.ozet_gizli ? 'makbuz-ozet gizli' : 'makbuz-ozet',
      text: m.ozet_gizli ? 'Özet gizli bir kaynağa bağlı; gösterilmiyor.' : (m.ozet || '(özet yok)') });
    return el('li', { class: 'makbuz-kart' }, ust, ozet, kaynakAlan.childNodes.length ? kaynakAlan : null);
  }
  function makbuzListesiniCiz() {
    const kapsayici = bosalt($('makbuz-listesi'));
    if (!makbuzVerisi) { return; }
    const q = ($('makbuz-ara').value || '').trim().toLocaleLowerCase('tr-TR');
    const secilen = makbuzVerisi.makbuzlar.filter(function (m) {
      if (!q) { return true; }
      const metin = ((m.ozet_gizli ? '' : (m.ozet || '')) + ' ' + (m.kaynaklar || []).join(' ')).toLocaleLowerCase('tr-TR');
      return metin.includes(q);
    });
    $('makbuz-sayac').textContent = q
      ? secilen.length + ' / ' + makbuzVerisi.makbuzlar.length + ' kayıt'
      : makbuzVerisi.toplam + ' kayıt';
    if (!secilen.length) {
      kapsayici.append(el('p', { class: 'bos', text: q ? '"' + $('makbuz-ara').value.trim() + '" ile eşleşen kayıt yok.' : 'Son ' + makbuzVerisi.gun + ' günde işlem kaydı yok.' }));
      return;
    }
    let sonGun = null;
    let gunUl = null;
    secilen.forEach(function (m) {
      const gun = makbuzGunu(m.zaman);
      if (gun !== sonGun) {
        sonGun = gun;
        kapsayici.append(el('div', { class: 'makbuz-gun', text: gun }));
        gunUl = el('ul', { class: 'liste' });
        kapsayici.append(gunUl);
      }
      gunUl.append(makbuzSatiri(m, true));
    });
  }
  async function makbuzlar() {
    const ozetAlan = bosalt($('makbuz-ozet'));
    const kapsayici = bosalt($('makbuz-listesi'));
    kapsayici.append(el('p', { class: 'bos', text: 'Yükleniyor…' }));
    try {
      makbuzVerisi = await api('/api/makbuzlar');
      $('makbuz-notu').textContent = 'Son ' + makbuzVerisi.gun + ' gündeki ajan işlem özetleri. Özetler ajan beyanıdır; kaynak dosyalarla doğrula.';
      const kaynakSet = new Set();
      let gizliSayi = 0;
      makbuzVerisi.makbuzlar.forEach(function (m) {
        (m.kaynaklar || []).forEach(function (k) { kaynakSet.add(k); });
        gizliSayi += (m.gizlenen && m.gizlenen.private) || 0;
      });
      const sonZaman = makbuzVerisi.makbuzlar.length ? zaman(makbuzVerisi.makbuzlar[0].zaman) : 'Yok';
      ozetAlan.append(
        kart('Toplam kayıt', String(makbuzVerisi.toplam), el('span', { class: 'rozet', text: 'Son ' + makbuzVerisi.gun + ' gün' })),
        kart('Dokunulan kaynak', String(kaynakSet.size), el('span', { class: 'rozet', text: 'Farklı dosya' })),
        kart('Son kayıt', sonZaman, el('span', { class: 'rozet ' + (makbuzVerisi.makbuzlar.length ? 'iyi' : ''), text: makbuzVerisi.makbuzlar.length ? 'Güncel' : 'Boş' })),
        kart('Saklanan gizli kaynak', String(gizliSayi), el('span', { class: 'rozet ' + (gizliSayi ? 'uyari' : 'iyi'), text: gizliSayi ? 'Gizlilik koruması' : 'Temiz' }))
      );
      makbuzListesiniCiz();
    } catch (error) {
      bosalt(kapsayici).append(el('p', { class: 'bos', text: error.message }));
    }
  }

  // --- hafıza -----------------------------------------------------------
  const HAFIZA_ACIKLAMA = {
    'Core.md': 'Kimlik, çalışma biçimi ve temel bağlam',
    'Kurallar.md': 'Ajanların her oturumda uyması gereken kurallar',
    'Last-Session.md': 'Son oturum özetleri ve devir notları',
    'Threads.md': 'Açık kalan konular ve takip başlıkları',
    'Journal.md': 'Dönemsel gözlemler ve çalışma günlüğü'
  };
  let sonHafizaOnizleme = 0;
  async function hafizaOnizle(yol, ad) {
    const istek = ++sonHafizaOnizleme;
    const baslik = $('hafiza-onizleme-baslik');
    const metaAlan = $('hafiza-onizleme-meta');
    const alan = $('hafiza-onizleme');
    baslik.textContent = ad || 'Önizleme';
    metaAlan.textContent = yol || '';
    bosalt(alan).append(el('p', { class: 'bos', text: 'Yükleniyor…' }));
    try {
      const not = await api('/api/not?yol=' + encodeURIComponent(yol));
      if (istek !== sonHafizaOnizleme) { return; }
      mdCiz(alan, (not.metin || '') + (not.kisaltildi ? '\n\n*… (not kısaltıldı)*' : ''));
    } catch (error) {
      if (istek !== sonHafizaOnizleme) { return; }
      bosalt(alan).append(el('p', { class: 'bos', text: error.message }));
    }
  }
  function hafizaSatiriBagla(satir, yol, ad) {
    if (!yol) { return; }
    satir.classList.add('sonuc');
    satir.tabIndex = 0;
    const ac = function () {
      document.querySelectorAll('#gorunum-hafiza .sonuc.secili').forEach(function (n) { n.classList.remove('secili'); });
      satir.classList.add('secili');
      hafizaOnizle(yol, ad);
    };
    satir.addEventListener('click', ac);
    satir.addEventListener('keydown', function (e) { if (e.key === 'Enter') { ac(); } });
  }
  async function hafiza() {
    const ozetAlan = bosalt($('hafiza-ozet'));
    const liste = bosalt($('hafiza-listesi'));
    const cekirdekListe = bosalt($('hafiza-cekirdek'));
    liste.append(el('li', { class: 'bos', text: 'Yükleniyor…' }));
    try {
      const veri = await api('/api/hafiza');
      bosalt(liste);
      const durumMetin = HAFIZA[veri.durum] || veri.durum || '';
      const durumSinif = veri.durum === 'within_limit' || veri.durum === 'ok' ? 'iyi'
        : (veri.durum === 'needs_attention' || veri.durum === 'needs_rewrite' ? 'kotu' : 'uyari');
      $('hafiza-notu').textContent = (veri.dizin ? veri.dizin + ': ' : '') + durumMetin + (veri.neden ? ' · ' + veri.neden : '');
      const dosyalar = veri.dosyalar || [];
      const cekirdek = veri.cekirdek || [];
      let topKarakter = 0, topSinir = 0, topTasinacak = 0;
      dosyalar.forEach(function (f) {
        topKarakter += f.karakter || 0;
        topSinir += f.sinir || 0;
        topTasinacak += f.tasinacak || 0;
      });
      const yuzdeTop = topSinir ? Math.round((topKarakter / topSinir) * 100) : 0;
      const dolulukSinif = yuzdeTop >= 95 ? 'kotu' : (yuzdeTop >= 70 ? 'uyari' : 'iyi');
      ozetAlan.append(
        kart('Genel durum', durumMetin || 'Bilinmiyor', el('span', { class: 'rozet ' + durumSinif, text: veri.durum || '?' })),
        kart('Limit doluluğu', topSinir ? '%' + yuzdeTop : 'Sınırsız',
          el('span', { class: 'rozet ' + dolulukSinif, text: topKarakter + ' / ' + (topSinir || 'sınırsız') + ' karakter' })),
        kart('Arşive taşınacak', topTasinacak ? topTasinacak + ' kar.' : '0',
          el('span', { class: 'rozet ' + (topTasinacak ? 'uyari' : 'iyi'), text: topTasinacak ? 'Sıkıştırma hazır' : 'Gerekmiyor' })),
        kart('Hafıza dosyaları', String(dosyalar.length + cekirdek.length),
          el('span', { class: 'rozet', text: veri.dizin || 'Companion' }))
      );
      const sikistirBtn = $('sikistir');
      const sikistirNot = $('hafiza-sikistir-not');
      sikistirBtn.disabled = SALT_OKUNUR || !topTasinacak;
      sikistirNot.textContent = SALT_OKUNUR
        ? 'Salt okunur modda sıkıştırma kapalı.'
        : (topTasinacak ? topTasinacak + ' karakter arşive taşınacak; hiçbir girdi silinmez.' : 'Tüm dosyalar sınır içinde; şu an sıkıştırma gerekmiyor.');

      if (!dosyalar.length) {
        liste.append(el('li', { class: 'bos', text: 'Sınırı olan hafıza dosyası yok.' }));
      }
      dosyalar.forEach(function (f) {
        const yuzde = f.sinir ? Math.min(100, Math.round(((f.karakter || 0) / f.sinir) * 100)) : 0;
        const renkSinif = yuzde >= 95 ? 'kotu' : (yuzde >= 70 ? 'uyari' : '');
        const ic = el('div', { class: 'doluluk-ic ' + renkSinif });
        ic.style.width = yuzde + '%';
        const tasinacak = f.tasinacak ? ' · taşınacak ' + f.tasinacak + ' kar.' : '';
        const aciklama = HAFIZA_ACIKLAMA[f.ad] ? el('div', { class: 'sutun-aciklama', text: HAFIZA_ACIKLAMA[f.ad] }) : null;
        const satir = el('li', {},
          el('strong', { text: f.ad }),
          aciklama,
          el('div', { class: 'ust-bilgi' },
            el('span', { text: (f.karakter ?? 0) + ' / ' + (f.sinir || 'sınırsız') + ' karakter (' + (f.sinir ? '%' + yuzde : 'sınırsız') + ')' + tasinacak }),
            el('span', { class: 'rozet ' + (renkSinif || 'iyi'), text: HAFIZA[f.durum] || f.durum || '' })),
          el('div', { class: 'doluluk-cubuk' }, ic));
        hafizaSatiriBagla(satir, f.yol, f.ad);
        liste.append(satir);
      });

      if (!cekirdek.length) {
        cekirdekListe.append(el('li', { class: 'bos', text: 'Başka görünür hafıza dosyası yok (önce Eşitle çalıştırabilirsin).' }));
      }
      cekirdek.forEach(function (c) {
        const aciklama = HAFIZA_ACIKLAMA[c.ad] ? el('div', { class: 'sutun-aciklama', text: HAFIZA_ACIKLAMA[c.ad] }) : null;
        const satir = el('li', {},
          el('strong', { text: c.ad }),
          aciklama,
          el('div', { class: 'ust-bilgi' },
            el('span', { text: (c.karakter ?? 0) + ' karakter' }),
            el('span', { class: 'rozet', text: 'Salt okunur' })));
        hafizaSatiriBagla(satir, c.yol, c.ad);
        cekirdekListe.append(satir);
      });
    } catch (error) {
      bosalt(liste).append(el('li', { class: 'bos', text: error.message }));
    }
  }
  async function sikistir() {
    if (!window.confirm('Eski Last-Session/Threads girdileri arşive aynen taşınacak; hiçbir şey silinmez. Devam edilsin mi?')) { return; }
    try {
      const sonuc = await api('/api/hafiza/sikistir', {});
      bildir('Sıkıştırma: ' + (HAFIZA[sonuc.durum] || sonuc.durum) + (sonuc.neden ? ' · ' + sonuc.neden : ''));
    } catch (error) { bildir('Sıkıştırılamadı: ' + error.message, true); }
    hafiza();
  }

  // --- gözden geçir -----------------------------------------------------
  let sonGozdenYukleme = 0;
  let sonGozdenOnizleme = 0;
  async function gozdenOnizle(id) {
    const istek = ++sonGozdenOnizleme;
    const alan = $('gozden-onizleme'); const baslik = $('gozden-onizleme-baslik');
    try {
      const kayit = await api('/api/kayit?id=' + encodeURIComponent(id));
      if (istek !== sonGozdenOnizleme) { return; }
      baslik.textContent = kayit.baslik + ' (' + kayit.kaynak + ')';
      mdCiz(alan, kayit.metin + (kayit.kisaltildi ? '\n\n*[Kısaltıldı]*' : ''));
    } catch (error) {
      if (istek !== sonGozdenOnizleme) { return; }
      baslik.textContent = 'Önizleme';
      bosalt(alan).append(el('p', { class: 'bos', text: error.message }));
    }
  }
  function gozdenKaynak(row) {
    if (!row.record_id) { return el('span', { text: row.path }); }
    const dugme = el('button', { type: 'button', class: 'kaynak-btn', text: row.path });
    dugme.addEventListener('click', function () { gozdenOnizle(row.record_id); });
    return dugme;
  }

  async function gozgecir() {
    const istek = ++sonGozdenYukleme;
    sonGozdenOnizleme += 1;
    $('gozden-onizleme-baslik').textContent = 'Önizleme';
    $('gozden-onizleme').textContent = 'Kayıt seçin…';
    const inboxDiv = bosalt($('gozden-inbox'));
    const konularList = bosalt($('gozden-konular'));
    const gorevDiv = bosalt($('gozden-gorevler'));
    const taslaklarList = bosalt($('gozden-taslaklar'));
    const ozet = bosalt($('gozden-ozet'));
    try {
      const veri = await api('/api/gozden-gecir');
      if (istek !== sonGozdenYukleme) { return; }
      const inbox = veri.inbox || {};
      const inboxSayi = inbox.count ?? 0;
      $('gozden-sayi-inbox').textContent = String(inboxSayi);
      inboxDiv.append(el('p', { text: 'Öğe sayısı: ' + inboxSayi + (inbox.status ? ' (' + inbox.status + ')' : '') }));
      if (inbox.folders && inbox.folders.length) {
        const ul = el('ul', { class: 'liste' });
        inbox.folders.forEach(function (f) {
          ul.append(el('li', {}, el('strong', { text: f.folder }), el('div', { class: 'ust-bilgi', text: 'Öğe: ' + (f.notes ?? 0) +
            (f.oldest_days == null ? '' : ' · En eski: ' + f.oldest_days + ' gün') })));
        });
        inboxDiv.append(ul);
      }
      const bayat = veri.bayat_konular || [];
      $('gozden-sayi-konular').textContent = String(bayat.length);
      if (!bayat.length) {
        konularList.append(el('li', { class: 'bos', text: 'Bayat konu yok.' }));
      } else {
        bayat.forEach(function (k) {
          konularList.append(el('li', {},
            el('strong', { text: k.title }),
            el('div', { class: 'ust-bilgi' },
              gozdenKaynak(k),
              el('span', { text: k.age_days == null ? '' : 'Yaş: ' + k.age_days + ' gün' }),
              el('span', { text: k.last_date ? 'Son: ' + k.last_date : '' }))
          ));
        });
      }
      const gorevlerData = veri.gorevler || {};
      const bayatGorevSayi = gorevlerData.stale_count ?? 0;
      $('gozden-sayi-gorevler').textContent = String(bayatGorevSayi);
      gorevDiv.append(el('p', { text: 'Açık: ' + (gorevlerData.open_count ?? 0) + ' · Bayat: ' + bayatGorevSayi }));
      const staleTasks = gorevlerData.stale_tasks || [];
      if (staleTasks.length) {
        const ul = el('ul', { class: 'liste' });
        staleTasks.forEach(function (st) {
          ul.append(el('li', {}, el('strong', { text: st.title }),
            el('div', { class: 'ust-bilgi' }, gozdenKaynak(st),
              el('span', { class: 'rozet', text: DURUM[st.status] || st.status || '' }),
              el('span', { text: st.age_days == null ? '' : 'Yaş: ' + st.age_days + ' gün' }))));
        });
        gorevDiv.append(ul);
      }
      const taslaklar = veri.taslaklar || [];
      $('gozden-sayi-taslaklar').textContent = String(taslaklar.length);
      if (!taslaklar.length) {
        taslaklarList.append(el('li', { class: 'bos', text: 'Taslak not yok.' }));
      } else {
        taslaklar.forEach(function (t) {
          const satir = el('li', { class: 'sonuc', tabIndex: 0 },
            el('strong', { text: t.baslik }),
            el('div', { class: 'ust-bilgi' }, el('span', { class: 'rozet', text: t.durum || 'taslak' }), el('span', { text: t.kaynak || '' }), el('span', { text: zaman(t.tarih) }))
          );
          const ac = function () { gozdenOnizle(t.id); };
          satir.addEventListener('click', ac);
          satir.addEventListener('keydown', function (e) { if (e.key === 'Enter') { ac(); } });
          taslaklarList.append(satir);
        });
      }
      const toplam = inboxSayi + bayat.length + bayatGorevSayi + taslaklar.length;
      ozet.append(
        el('span', { class: 'rozet ' + (toplam ? 'uyari' : 'iyi'), text: toplam ? toplam + ' dikkat öğesi' : 'Her şey güncel' }),
        el('span', { class: 'rozet', text: inboxSayi + ' gelen kutusu' }),
        el('span', { class: 'rozet', text: bayat.length + ' bayat konu' }),
        el('span', { class: 'rozet', text: taslaklar.length + ' taslak' })
      );
    } catch (error) {
      if (istek === sonGozdenYukleme) {
        inboxDiv.append(el('p', { class: 'bos', text: error.message }));
      }
    }
  }

  // --- graf -------------------------------------------------------------
  const GRAF_RENK = { knowledge: '#f9d71c', tasks: '#67df70', daily: '#8ab4f8', companion: '#ffb4ab', diger: '#7dd3fc' };
  const GRAF_ETIKET = { knowledge: 'Bilgi', tasks: 'Görevler', daily: 'Günlük', companion: 'Hafıza', diger: 'Diğer' };
  function grafKategori(tur) {
    const k = String(tur || '').toLowerCase();
    if (k === 'knowledge' || k.includes('knowledge')) { return 'knowledge'; }
    if (k === 'tasks' || k.includes('task')) { return 'tasks'; }
    if (k === 'daily' || k.includes('daily')) { return 'daily'; }
    if (k === 'companion' || k.includes('companion')) { return 'companion'; }
    return 'diger';
  }
  function grafEtiket(tur) { return GRAF_ETIKET[grafKategori(tur)] || 'Diğer'; }
  const BEYIN_SAG = [
    [0.03, -0.84], [0.11, -0.96], [0.24, -0.99], [0.35, -0.95], [0.48, -0.92],
    [0.57, -0.84], [0.69, -0.77], [0.75, -0.65], [0.85, -0.54], [0.87, -0.40],
    [0.95, -0.26], [0.92, -0.12], [0.98, 0.03], [0.94, 0.17], [0.93, 0.31],
    [0.86, 0.43], [0.82, 0.56], [0.73, 0.67], [0.64, 0.78], [0.53, 0.85],
    [0.43, 0.94], [0.31, 0.96], [0.19, 0.99], [0.09, 0.93], [0.03, 0.82],
    [0.04, 0.56], [0.03, 0.28], [0.04, 0.00], [0.03, -0.28], [0.04, -0.56]
  ];
  const BEYIN_IC = BEYIN_SAG.map(function (p) {
    return [0.46 + (p[0] - 0.46) * 0.82, p[1] * 0.85];
  });
  const BEYIN_DEVRE = [
    [[0.84, -0.56], [1.14, -0.56], [1.26, -0.68], [1.46, -0.68]],
    [[0.94, -0.22], [1.18, -0.22], [1.28, -0.32], [1.44, -0.32]],
    [[0.95, 0.04], [1.48, 0.04]],
    [[0.86, 0.36], [1.14, 0.36], [1.26, 0.48], [1.44, 0.48]],
    [[0.70, 0.66], [1.04, 0.66], [1.18, 0.78], [1.42, 0.78]]
  ];
  let aktifGraf = null;
  let grafMod = 'beyin';
  let grafDinleyiciKuruldu = false;
  function grafRenk(tur) { return GRAF_RENK[grafKategori(tur)] || '#7dd3fc'; }

  function metinHash(s) {
    let h = 2166136261;
    for (let i = 0; i < s.length; i += 1) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return (h >>> 0);
  }

  function cokgendeMi(px, py, poly) {
    let ic = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
      if (((yi > py) !== (yj > py)) && (px < (xj - xi) * (py - yi) / ((yj - yi) || 1e-9) + xi)) { ic = !ic; }
    }
    return ic;
  }

  function enYakinNokta(px, py, poly) {
    let enX = poly[0][0], enY = poly[0][1], enD = Infinity;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const ax = poly[j][0], ay = poly[j][1], bx = poly[i][0], by = poly[i][1];
      const dx = bx - ax, dy = by - ay;
      const len2 = dx * dx + dy * dy || 1e-9;
      const t = Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len2));
      const qx = ax + t * dx, qy = ay + t * dy;
      const d = (px - qx) * (px - qx) + (py - qy) * (py - qy);
      if (d < enD) { enD = d; enX = qx; enY = qy; }
    }
    return [enX, enY];
  }

  function beyinMetrik(genislik, yukseklik) {
    const ry = Math.min(yukseklik * 0.46, genislik * 0.38);
    const rx = ry * 0.82;
    return { cx: genislik / 2, cy: yukseklik / 2, rx: rx, ry: ry };
  }

  function beyinSinirla(n, m) {
    const taraf = n.taraf;
    let ax = (n.x - m.cx) / m.rx * taraf;
    let ny = (n.y - m.cy) / m.ry;
    if (!cokgendeMi(ax, ny, BEYIN_IC)) {
      const p = enYakinNokta(ax, ny, BEYIN_IC);
      ax = p[0]; ny = p[1];
      n.vx *= 0.45; n.vy *= 0.45;
    }
    n.x = m.cx + ax * taraf * m.rx;
    n.y = m.cy + ny * m.ry;
  }

  function beyinHedef(tur, hash, solSayi, sagSayi) {
    const kat = grafKategori(tur);
    let taraf, yMerkez, yYay;
    if (kat === 'knowledge') { taraf = -1; yMerkez = -0.22; yYay = 0.56; }
    else if (kat === 'companion') { taraf = 1; yMerkez = -0.45; yYay = 0.38; }
    else if (kat === 'daily') { taraf = 1; yMerkez = 0.05; yYay = 0.42; }
    else if (kat === 'tasks') { taraf = 1; yMerkez = 0.54; yYay = 0.32; }
    else { taraf = (hash % 2 === 0) ? -1 : 1; yMerkez = 0.25; yYay = 0.55; }
    // Tek kategori baskınsa iki yarımküreyi dengeli doldur.
    if (solSayi === 0 || sagSayi === 0) { taraf = (hash % 2 === 0) ? -1 : 1; yMerkez = 0; yYay = 0.78; }
    const u1 = ((hash & 0xffff) / 65535);
    const u2 = (((hash >>> 16) & 0xffff) / 65535);
    let ax = 0.16 + u1 * 0.66;
    let ny = Math.max(-0.82, Math.min(0.82, yMerkez + (u2 - 0.5) * 2 * yYay));
    if (!cokgendeMi(ax, ny, BEYIN_IC)) {
      const p = enYakinNokta(ax, ny, BEYIN_IC);
      ax = p[0]; ny = p[1];
    }
    return { taraf: taraf, ax: ax, ny: ny };
  }

  function grafSimule(veri, mod) {
    const genislik = Math.max(320, $('graf-tuval').clientWidth);
    const yukseklik = Math.max(240, $('graf-tuval').clientHeight);
    const m = beyinMetrik(genislik, yukseklik);
    let solAday = 0, sagAday = 0;
    veri.dugumler.forEach(function (n) {
      const kat = grafKategori(n.tur);
      if (kat === 'knowledge') { solAday += 1; }
      else if (kat === 'companion' || kat === 'daily' || kat === 'tasks') { sagAday += 1; }
      else { solAday += 1; sagAday += 1; }
    });
    const dugumler = veri.dugumler.map(function (n) {
      const h = metinHash(n.id);
      const hedef = beyinHedef(n.tur, h, solAday, sagAday);
      let x, y;
      if (mod === 'beyin') {
        x = m.cx + hedef.ax * hedef.taraf * m.rx;
        y = m.cy + hedef.ny * m.ry;
      } else {
        const aci = (h % 3600) / 3600 * Math.PI * 2;
        const yaricap = Math.min(genislik, yukseklik) * (0.16 + ((h >>> 12) % 1000) / 1000 * 0.24);
        x = genislik / 2 + Math.cos(aci) * yaricap;
        y = yukseklik / 2 + Math.sin(aci) * yaricap;
      }
      return { veri: n, x: x, y: y, vx: 0, vy: 0, derece: 0, taraf: hedef.taraf,
        hedefX: m.cx + hedef.ax * hedef.taraf * m.rx, hedefY: m.cy + hedef.ny * m.ry };
    });
    const indeks = {};
    dugumler.forEach(function (d) { indeks[d.veri.id] = d; });
    const kenarlar = veri.kenarlar.map(function (e) { return { a: indeks[e.kaynak], b: indeks[e.hedef] }; })
      .filter(function (e) { return e.a && e.b; });
    const komsu = {};
    kenarlar.forEach(function (e) {
      e.a.derece += 1; e.b.derece += 1;
      (komsu[e.a.veri.id] = komsu[e.a.veri.id] || new Set()).add(e.b.veri.id);
      (komsu[e.b.veri.id] = komsu[e.b.veri.id] || new Set()).add(e.a.veri.id);
    });
    return { dugumler: dugumler, kenarlar: kenarlar, komsu: komsu, olcek: 1, panX: 0, panY: 0,
      secili: null, seciliTur: null, uzerinde: null, genislik: genislik, yukseklik: yukseklik, sabit: null, kare: 0,
      mod: mod, metrik: m, ham: veri };
  }

  function grafFizik(durum) {
    const d = durum.dugumler;
    const beyin = durum.mod === 'beyin';
    const itme = beyin ? 1750 : 4600;
    const hedefMesafe = beyin ? 76 : 165;
    for (let i = 0; i < d.length; i += 1) {
      for (let j = i + 1; j < d.length; j += 1) {
        let dx = d[j].x - d[i].x, dy = d[j].y - d[i].y;
        let uzak = Math.sqrt(dx * dx + dy * dy) || 0.01;
        if (uzak > (beyin ? 260 : 900)) { continue; }
        const kuvvet = Math.min(18, itme / (uzak * uzak));
        dx /= uzak; dy /= uzak;
        d[i].vx -= dx * kuvvet; d[i].vy -= dy * kuvvet;
        d[j].vx += dx * kuvvet; d[j].vy += dy * kuvvet;
      }
    }
    durum.kenarlar.forEach(function (e) {
      let dx = e.b.x - e.a.x, dy = e.b.y - e.a.y;
      const uzak = Math.sqrt(dx * dx + dy * dy) || 0.01;
      const k = beyin ? (e.a.taraf === e.b.taraf ? 0.012 : 0.004) : 0.014;
      const kuvvet = (uzak - hedefMesafe) * k;
      dx /= uzak; dy /= uzak;
      e.a.vx += dx * kuvvet; e.a.vy += dy * kuvvet;
      e.b.vx -= dx * kuvvet; e.b.vy -= dy * kuvvet;
    });
    const cx = durum.genislik / 2, cy = durum.yukseklik / 2;
    d.forEach(function (n) {
      if (durum.sabit === n) { n.vx = 0; n.vy = 0; return; }
      if (beyin) {
        n.vx += (n.hedefX - n.x) * 0.008;
        n.vy += (n.hedefY - n.y) * 0.008;
        n.vx *= 0.80; n.vy *= 0.80;
        n.x += n.vx; n.y += n.vy;
        beyinSinirla(n, durum.metrik);
      } else {
        n.vx += (cx - n.x) * 0.0012; n.vy += (cy - n.y) * 0.0012;
        n.vx *= 0.86; n.vy *= 0.86;
        n.x += n.vx; n.y += n.vy;
      }
    });
  }

  function kapaliEgri(ctx, noktalar) {
    const n = noktalar.length;
    const son = noktalar[n - 1], ilk = noktalar[0];
    ctx.beginPath();
    ctx.moveTo((son[0] + ilk[0]) / 2, (son[1] + ilk[1]) / 2);
    for (let i = 0; i < n; i += 1) {
      const p = noktalar[i], q = noktalar[(i + 1) % n];
      ctx.quadraticCurveTo(p[0], p[1], (p[0] + q[0]) / 2, (p[1] + q[1]) / 2);
    }
    ctx.closePath();
  }

  function beyinArkaPlanCiz(ctx, durum) {
    const m = durum.metrik;
    const olcek = durum.olcek;
    // Simetrik dış devre izleri
    ctx.save();
    ctx.strokeStyle = 'rgba(56, 178, 255, 0.18)';
    ctx.fillStyle = 'rgba(86, 214, 255, 0.34)';
    ctx.lineWidth = 1.2 / olcek;
    [-1, 1].forEach(function (taraf) {
      BEYIN_DEVRE.forEach(function (yol) {
        ctx.beginPath();
        yol.forEach(function (p, idx) {
          const x = m.cx + p[0] * taraf * m.rx, y = m.cy + p[1] * m.ry;
          if (idx === 0) { ctx.moveTo(x, y); } else { ctx.lineTo(x, y); }
        });
        ctx.stroke();
        const uc = yol[yol.length - 1];
        const ux = m.cx + uc[0] * taraf * m.rx, uy = m.cy + uc[1] * m.ry;
        ctx.beginPath();
        ctx.arc(ux, uy, 3.2 / olcek, 0, Math.PI * 2);
        ctx.fill();
        ctx.beginPath();
        ctx.arc(ux, uy, 7.5 / olcek, 0, Math.PI * 2);
        ctx.stroke();
      });
    });
    // İki yarımküre silüeti (iç çizgisiz, kenar derinlik gölgeli)
    [-1, 1].forEach(function (taraf) {
      const pts = BEYIN_SAG.map(function (p) { return [m.cx + p[0] * taraf * m.rx, m.cy + p[1] * m.ry]; });
      const grad = ctx.createRadialGradient(m.cx + 0.38 * taraf * m.rx, m.cy - 0.08 * m.ry, m.rx * 0.08,
        m.cx + 0.38 * taraf * m.rx, m.cy, m.ry * 1.04);
      grad.addColorStop(0, 'rgba(32, 134, 232, 0.16)');
      grad.addColorStop(0.68, 'rgba(18, 92, 198, 0.22)');
      grad.addColorStop(1, 'rgba(56, 206, 255, 0.32)');
      ctx.save();
      kapaliEgri(ctx, pts);
      ctx.fillStyle = grad;
      ctx.fill();
      ctx.shadowColor = 'rgba(56, 214, 255, 0.75)';
      ctx.shadowBlur = 24;
      ctx.strokeStyle = 'rgba(116, 232, 255, 0.85)';
      ctx.lineWidth = 2.2 / olcek;
      ctx.stroke();
      ctx.restore();
      // Kenar içi yumuşak derinlik halkası (iç alanı boş bırakır)
      ctx.save();
      kapaliEgri(ctx, pts);
      ctx.clip();
      kapaliEgri(ctx, pts);
      ctx.strokeStyle = 'rgba(84, 214, 255, 0.14)';
      ctx.lineWidth = 14 / olcek;
      ctx.stroke();
      ctx.restore();
    });
    ctx.restore();
  }

  function grafCiz(durum, ctx, dpr) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, durum.genislik, durum.yukseklik);
    ctx.save();
    ctx.translate(durum.panX, durum.panY);
    ctx.scale(durum.olcek, durum.olcek);
    if (durum.mod === 'beyin') { beyinArkaPlanCiz(ctx, durum); }
    const odak = durum.uzerinde || durum.secili;
    const turOdak = !odak ? durum.seciliTur : null;
    const komsular = odak ? (durum.komsu[odak] || new Set()) : null;
    durum.kenarlar.forEach(function (e) {
      const vurgulu = odak
        ? (e.a.veri.id === odak || e.b.veri.id === odak)
        : (turOdak && (grafKategori(e.a.veri.tur) === turOdak || grafKategori(e.b.veri.tur) === turOdak));
      const soluk = (odak || turOdak) && !vurgulu;
      ctx.strokeStyle = vurgulu
        ? 'rgba(249, 215, 28, 0.82)'
        : (soluk ? 'rgba(110, 175, 230, 0.10)' : (durum.mod === 'beyin' ? 'rgba(110, 210, 255, 0.30)' : 'rgba(139,148,158,.35)'));
      ctx.lineWidth = (vurgulu ? 1.8 : 1) / durum.olcek;
      ctx.beginPath();
      ctx.moveTo(e.a.x, e.a.y);
      if (durum.mod === 'beyin') {
        const mx = (e.a.x + e.b.x) / 2, my = (e.a.y + e.b.y) / 2;
        const dx = e.b.x - e.a.x, dy = e.b.y - e.a.y;
        ctx.quadraticCurveTo(mx - dy * 0.10, my + dx * 0.10, e.b.x, e.b.y);
      } else {
        ctx.lineTo(e.b.x, e.b.y);
      }
      ctx.stroke();
    });
    durum.dugumler.forEach(function (n) {
      const secili = durum.secili === n.veri.id;
      const uzerinde = durum.uzerinde === n.veri.id;
      const turSecili = turOdak && grafKategori(n.veri.tur) === turOdak;
      const ilgili = odak
        ? (secili || uzerinde || (komsular && komsular.has(n.veri.id)))
        : (!turOdak || turSecili);
      const r = (Math.min(10, 5.2 + Math.sqrt(n.derece) * 1.4) + (secili ? 2.5 : (uzerinde || turSecili ? 1.8 : 0))) / durum.olcek;
      const renk = grafRenk(n.veri.tur);
      ctx.save();
      ctx.globalAlpha = ilgili ? 1 : 0.20;
      if (durum.mod === 'beyin' && ilgili) {
        ctx.shadowColor = renk;
        ctx.shadowBlur = (secili || uzerinde || turSecili) ? 16 : 9;
      }
      ctx.beginPath();
      ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
      ctx.fillStyle = renk;
      ctx.fill();
      if (secili || uzerinde || turSecili) {
        ctx.lineWidth = 2 / durum.olcek;
        ctx.strokeStyle = '#ffffff';
        ctx.stroke();
      }
      ctx.restore();
    });
    if (durum.olcek > 0.5) {
      ctx.font = (11 / durum.olcek) + 'px ui-monospace, Menlo, monospace';
      ctx.textAlign = 'center';
      durum.dugumler.forEach(function (n) {
        const secili = durum.secili === n.veri.id;
        const uzerinde = durum.uzerinde === n.veri.id;
        const turSecili = turOdak && grafKategori(n.veri.tur) === turOdak;
        const ilgili = odak
          ? (secili || uzerinde || (komsular && komsular.has(n.veri.id)))
          : (!turOdak || turSecili);
        if (!ilgili) { return; }
        const etiket = n.veri.baslik.length > 22 ? n.veri.baslik.slice(0, 21) + '…' : n.veri.baslik;
        ctx.fillStyle = (secili || uzerinde || turSecili) ? '#f0f6fc' : (durum.mod === 'beyin' ? '#b8d4ee' : '#8b949e');
        ctx.fillText(etiket, n.x, n.y + 19 / durum.olcek);
      });
    }
    ctx.restore();
  }

  function grafBul(durum, olay) {
    const rect = $('graf-tuval').getBoundingClientRect();
    const x = (olay.clientX - rect.left - durum.panX) / durum.olcek;
    const y = (olay.clientY - rect.top - durum.panY) / durum.olcek;
    let en = null, mesafe = 15 / durum.olcek;
    durum.dugumler.forEach(function (n) {
      const d = Math.sqrt((n.x - x) * (n.x - x) + (n.y - y) * (n.y - y));
      if (d < mesafe) { mesafe = d; en = n; }
    });
    return en;
  }

  let grafIcerikIstek = 0;
  async function grafIcerik(yol) {
    const kutu = $('graf-icerik');
    const istek = ++grafIcerikIstek;
    kutu.textContent = 'Yükleniyor…';
    try {
      const not = await api('/api/not?yol=' + encodeURIComponent(yol));
      if (istek !== grafIcerikIstek) { return; }
      mdCiz(kutu, (not.metin || '') + (not.kisaltildi ? '\n\n*… (not kısaltıldı)*' : ''));
    } catch (error) {
      if (istek === grafIcerikIstek) { bosalt(kutu).append(el('p', { class: 'bos', text: error.message })); }
    }
  }

  function grafFiltreGuncelle() {
    const aktif = aktifGraf ? aktifGraf.seciliTur : null;
    document.querySelectorAll('#graf-lejant .graf-filtre').forEach(function (btn) {
      const secili = btn.dataset.tur === aktif;
      btn.classList.toggle('secili', secili);
      btn.setAttribute('aria-pressed', secili ? 'true' : 'false');
    });
  }

  function grafSec(durum, n) {
    durum.secili = n ? n.veri.id : null;
    const kutu = $('graf-secim');
    if (!n) {
      kutu.hidden = true;
      $('graf-icerik').textContent = 'Bir nota tıklayın…';
      return;
    }
    kutu.hidden = false;
    kutu.replaceChildren(
      el('div', { class: 'etiket', text: grafEtiket(n.veri.tur) }),
      el('h2', { text: n.veri.baslik }),
      el('p', { class: 'ust-bilgi', text: n.veri.id })
    );
    const gonder = el('button', { type: 'button', class: 'ikincil', text: 'sero-mem\'e gönder', title: 'Bu notu sero-mem hafızasına kaydet' });
    gonder.disabled = SALT_OKUNUR;
    gonder.addEventListener('click', function () { smGonder(n.veri.id, gonder); });
    kutu.append(gonder);
    grafIcerik(n.veri.id);
  }

  function grafDongu(tuval, durum, ctx, dpr) {
    const ciz = function () {
      if (aktifGraf !== durum || !tuval.isConnected) { return; }
      if ($('gorunum-graf').hidden) { requestAnimationFrame(ciz); return; }
      if (Math.abs(tuval.clientWidth - durum.olculenG) > 2 || Math.abs(tuval.clientHeight - durum.olculenY) > 2) {
        grafBaslat(durum.ham, durum); return;
      }
      if (durum.kare < 260) { grafFizik(durum); durum.kare += 1; }
      grafCiz(durum, ctx, dpr);
      requestAnimationFrame(ciz);
    };
    requestAnimationFrame(ciz);
  }

  function grafEtkilesim(tuval) {
    if (grafDinleyiciKuruldu) { return; }
    grafDinleyiciKuruldu = true;
    let basla = null;
    tuval.addEventListener('pointerdown', function (olay) {
      if (!aktifGraf) { return; }
      tuval.setPointerCapture(olay.pointerId);
      basla = { x: olay.clientX, y: olay.clientY, panX: aktifGraf.panX, panY: aktifGraf.panY,
        dugum: grafBul(aktifGraf, olay), tasindi: false };
      if (basla.dugum) { aktifGraf.sabit = basla.dugum; }
    });
    tuval.addEventListener('pointermove', function (olay) {
      if (!aktifGraf) { return; }
      if (!basla) {
        const hedef = grafBul(aktifGraf, olay);
        aktifGraf.uzerinde = hedef ? hedef.veri.id : null;
        tuval.style.cursor = hedef ? 'pointer' : 'grab';
        return;
      }
      const dx = olay.clientX - basla.x, dy = olay.clientY - basla.y;
      if (Math.abs(dx) + Math.abs(dy) > 4) { basla.tasindi = true; }
      if (basla.dugum) {
        const rect = tuval.getBoundingClientRect();
        basla.dugum.x = (olay.clientX - rect.left - aktifGraf.panX) / aktifGraf.olcek;
        basla.dugum.y = (olay.clientY - rect.top - aktifGraf.panY) / aktifGraf.olcek;
        if (aktifGraf.mod === 'beyin') { beyinSinirla(basla.dugum, aktifGraf.metrik); }
        basla.dugum.vx = 0; basla.dugum.vy = 0;
      } else {
        aktifGraf.panX = basla.panX + dx;
        aktifGraf.panY = basla.panY + dy;
      }
    });
    tuval.addEventListener('pointerleave', function () {
      if (aktifGraf && !basla) { aktifGraf.uzerinde = null; }
    });
    const bitir = function () {
      if (aktifGraf && basla && !basla.tasindi) {
        if (basla.dugum) { grafSec(aktifGraf, basla.dugum); }
        else { aktifGraf.seciliTur = null; grafFiltreGuncelle(); grafSec(aktifGraf, null); }
      }
      basla = null;
      if (aktifGraf) { aktifGraf.sabit = null; }
    };
    tuval.addEventListener('pointerup', bitir);
    tuval.addEventListener('pointercancel', bitir);
    tuval.addEventListener('wheel', function (olay) {
      if (!aktifGraf) { return; }
      olay.preventDefault();
      const rect = tuval.getBoundingClientRect();
      const mx = olay.clientX - rect.left, my = olay.clientY - rect.top;
      const faktor = olay.deltaY < 0 ? 1.12 : 1 / 1.12;
      const yeni = Math.min(3, Math.max(0.25, aktifGraf.olcek * faktor));
      aktifGraf.panX = mx - (mx - aktifGraf.panX) * (yeni / aktifGraf.olcek);
      aktifGraf.panY = my - (my - aktifGraf.panY) * (yeni / aktifGraf.olcek);
      aktifGraf.olcek = yeni;
    }, { passive: false });
  }

  function grafBaslat(veri, onceki) {
    const tuval = $('graf-tuval');
    const kutu = tuval.parentElement;
    if (kutu) { kutu.classList.toggle('beyin', grafMod === 'beyin'); }
    $('graf-mod').textContent = grafMod === 'beyin' ? 'Mod: Beyin' : 'Mod: Serbest';
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const rect = tuval.getBoundingClientRect();
    tuval.width = Math.max(1, Math.round(rect.width * dpr));
    tuval.height = Math.max(1, Math.round(rect.height * dpr));
    const ctx = tuval.getContext('2d');
    const durum = grafSimule(veri, grafMod);
    durum.olculenG = tuval.clientWidth; durum.olculenY = tuval.clientHeight;
    if (onceki) { durum.secili = onceki.secili; durum.seciliTur = onceki.seciliTur; }
    aktifGraf = durum;
    grafFiltreGuncelle();
    grafEtkilesim(tuval);
    grafDongu(tuval, durum, ctx, dpr);
  }

  async function graf() {
    const notu = $('graf-notu');
    if (aktifGraf && aktifGraf.ham) { grafBaslat(aktifGraf.ham, aktifGraf); notu.textContent = 'Güncelleniyor…'; }
    else { grafBaslat({ dugumler: [], kenarlar: [] }); notu.textContent = 'Yükleniyor…'; }
    try {
      const veri = await api('/api/graf');
      grafBaslat(veri, aktifGraf && aktifGraf.ham && aktifGraf.ham.dugumler.length ? aktifGraf : null);
      notu.textContent = veri.dugumler.length + ' not · ' + veri.kenarlar.length + ' bağlantı';
    } catch (error) {
      notu.textContent = error.message;
    }
  }

  // --- güncelleme -------------------------------------------------------
  const GUNCELLEME = {
    available: ['Yeni sürüm mevcut', 'uyari'],
    up_to_date: ['Güncel', 'iyi'],
    noop: ['Zaten güncel', 'iyi'],
    ahead: ['Geliştirme sürümü', 'iyi'],
    updated: ['Güncellendi', 'iyi'],
    recovery_required: ['Kurtarma gerekiyor', 'kotu'],
    disabled: ['Otomatik bildirim kapalı', ''],
    unknown: ['Henüz kontrol edilmedi', '']
  };
  let sonGuncellemeKontrol = null;
  function guncellemeKaynakDegisti() {
    const yerel = $('guncelleme-kaynak').value === 'yerel';
    $('guncelleme-paket-alan').hidden = !yerel;
    $('guncelleme-uygula').disabled = true;
    sonGuncellemeKontrol = null;
  }
  async function guncelleme() {
    const ozet = bosalt($('guncelleme-ozet'));
    $('guncelleme-uygula').disabled = true;
    sonGuncellemeKontrol = null;
    try {
      const veri = await api('/api/guncelleme');
      const bilgi = GUNCELLEME[veri.durum] || [veri.durum || 'Bilinmiyor', ''];
      ozet.append(
        kart('Mevcut sürüm', veri.mevcut ? 'v' + veri.mevcut : '?', el('span', { class: 'rozet', text: 'Kurulu kasa' })),
        kart('Durum', bilgi[0], el('span', { class: 'rozet ' + bilgi[1], text: veri.hedef ? 'Son: v' + veri.hedef : (veri.durum || 'bekliyor') })),
        kart('Veri güvenliği', 'Korunur', el('span', { class: 'rozet iyi', text: 'Notlar ve ayarlar değişmez' }))
      );
      if (veri.yarim_islem) {
        $('guncelleme-sonuc').textContent = 'Tamamlanmamış bir güncelleme işlemi var. Terminalde serobeyinn.py recover çalıştır.';
      } else if (veri.kontrol_zamani) {
        $('guncelleme-sonuc').textContent = 'Son kontrol: ' + zaman(veri.kontrol_zamani) + (veri.hedef ? ' · Son sürüm: v' + veri.hedef : '');
      } else {
        $('guncelleme-sonuc').textContent = 'Kaynak seçip Kontrol Et düğmesine bas.';
      }
      if (SALT_OKUNUR) {
        $('guncelleme-kontrol').disabled = true;
        $('guncelleme-uygula').disabled = true;
      }
    } catch (error) {
      $('guncelleme-sonuc').textContent = error.message;
    }
  }
  async function guncellemeKontrolEt() {
    const dugme = $('guncelleme-kontrol');
    const kaynak = $('guncelleme-kaynak').value;
    const paket = $('guncelleme-paket').value.trim();
    if (kaynak === 'yerel' && !paket) {
      bildir('Yerel .zip paket yolunu gir.', true);
      return;
    }
    dugme.disabled = true;
    $('guncelleme-uygula').disabled = true;
    $('guncelleme-sonuc').textContent = 'Kontrol ediliyor…';
    try {
      const res = await api('/api/guncelleme/kontrol', { kaynak: kaynak, paket: paket });
      sonGuncellemeKontrol = { kaynak: kaynak, paket: paket, sonuc: res };
      const bilgi = GUNCELLEME[res.durum] || [res.durum || 'Bilinmiyor', ''];
      if (res.durum === 'available') {
        $('guncelleme-sonuc').textContent = 'Yeni sürüm hazır: v' + res.mevcut + ' -> v' + res.hedef + ' (' + kaynak + '). Onaylayarak güncelleyebilirsin.';
        $('guncelleme-uygula').disabled = SALT_OKUNUR;
        bildir('Yeni sürüm bulundu: v' + res.hedef);
      } else {
        $('guncelleme-sonuc').textContent = bilgi[0] + ' (mevcut: v' + (res.mevcut || '?') + (res.hedef ? ', kaynak: v' + res.hedef : '') + ').';
        bildir(bilgi[0]);
      }
    } catch (error) {
      $('guncelleme-sonuc').textContent = 'Hata: ' + error.message;
      bildir('Kontrol başarısız: ' + error.message, true);
    }
    dugme.disabled = SALT_OKUNUR;
  }
  async function guncellemeUygula() {
    if (!sonGuncellemeKontrol || sonGuncellemeKontrol.sonuc.durum !== 'available') { return; }
    const hedef = sonGuncellemeKontrol.sonuc.hedef || 'yeni sürüm';
    if (!window.confirm('v' + hedef + ' sürümüne güncellenecek. Önce otomatik yedek alınır, hata olursa geri alınabilir ve kullanıcı notlarına dokunulmaz. Devam edilsin mi?')) {
      return;
    }
    const dugme = $('guncelleme-uygula');
    dugme.disabled = true;
    $('guncelleme-sonuc').textContent = 'Yedekleniyor, doğrulanıyor ve güncelleniyor…';
    try {
      const res = await api('/api/guncelleme/uygula', {
        kaynak: sonGuncellemeKontrol.kaynak,
        paket: sonGuncellemeKontrol.paket,
        onay: true
      });
      $('guncelleme-sonuc').textContent = 'Güncelleme tamamlandı: v' + res.surum + '. Yeni sürümün açılması için SeroBeyinn Web.command ile yeniden başlat.';
      bildir('Güncellendi: v' + res.surum);
    } catch (error) {
      $('guncelleme-sonuc').textContent = 'Güncellenemedi: ' + error.message;
      bildir('Güncellenemedi: ' + error.message, true);
      dugme.disabled = SALT_OKUNUR;
    }
  }

  // --- canlı hafıza (sero-mem köprüsü) ---------------------------------
  let smSira = 0, smZamanlayici = null, smProjeYuklendi = false;
  function smDizi(veri) {
    if (Array.isArray(veri)) { return veri; }
    if (!veri || typeof veri !== 'object') { return []; }
    let hepsi = [];
    ['items', 'observations', 'summaries', 'sessions', 'results', 'data'].forEach(function (k) {
      if (Array.isArray(veri[k])) { hepsi = hepsi.concat(veri[k]); }
    });
    return hepsi;
  }
  function smMetin(k) {
    const parcalar = [];
    ['narrative', 'text', 'subtitle', 'learned', 'completed', 'investigated', 'next_steps', 'notes'].forEach(function (alan) {
      if (typeof k[alan] === 'string' && k[alan].trim() && parcalar.indexOf(k[alan].trim()) < 0) { parcalar.push(k[alan].trim()); }
    });
    return parcalar.join('\n\n');
  }
  let smAktarilan = [];
  function smAnahtar(tur, kimlik) { return tur + ':' + String(kimlik); }
  const SM_ONCELIK = { aktarildi: 3, gizli: 2, silindi: 1 };
  function smGorulen() {
    const harita = new Map();
    smAktarilan.forEach(function (r) {
      if (r.kimlik === '' || r.kimlik === undefined) { return; }
      const anahtar = smAnahtar(r.tur, r.kimlik);
      if ((SM_ONCELIK[r.durum] || 0) > (SM_ONCELIK[harita.get(anahtar)] || 0)) { harita.set(anahtar, r.durum); }
    });
    return harita;
  }
  function smAktarilanCiz() {
    const liste = bosalt($('sm-aktarilan'));
    const kayitlar = smAktarilan.filter(function (r) { return r.durum !== 'gizli'; });
    const gizli = smAktarilan.length - kayitlar.length;
    const aktif = kayitlar.filter(function (r) { return r.durum === 'aktarildi'; }).length;
    $('sm-aktarilan-sayac').textContent = aktif + ' aktif · ' + (kayitlar.length - aktif) + ' silindi' + (gizli ? ' · ' + gizli + ' gizli' : '');
    if (!kayitlar.length) { liste.append(el('li', { class: 'bos', text: 'Henüz kasaya aktarılan kayıt yok.' })); return; }
    kayitlar.forEach(function (r) {
      const silindi = r.durum !== 'aktarildi';
      const bilgi = el('div', { class: 'ust-bilgi' },
        el('span', { class: 'rozet ' + (silindi ? 'kotu' : 'iyi'), text: silindi ? 'silindi' : 'aktarıldı' }),
        el('span', { class: 'rozet', text: r.tur === 'summary' ? 'özet' : 'gözlem' }),
        r.proje ? el('span', { class: 'rozet', text: '#' + r.proje, title: r.proje }) : null,
        el('span', { text: r.tarih || '' }),
        silindi && r.silme_tarihi ? el('span', { text: 'silindi: ' + r.silme_tarihi }) : null);
      const satir = el('li', { class: 'sm-aktarim' + (silindi ? ' silindi' : '') },
        el('div', { class: 'sm-aktarim-ana' }, el('strong', { text: r.baslik || r.yol }), bilgi, el('code', { class: 'sm-yol', text: r.yol })));
      if (!silindi) {
        const sil = el('button', { type: 'button', class: 'ikincil', text: 'Sil' });
        sil.disabled = SALT_OKUNUR;
        sil.addEventListener('click', async function () {
          if (!window.confirm('Bu not kasadan silinsin mi?\n' + r.yol + '\n\nYedeği state klasörüne kopyalanır, kayıt "silindi" olarak defterde kalır.')) { return; }
          sil.disabled = true;
          try {
            const sonuc = await api('/api/seromem/sil', { id: r.id });
            bildir(sonuc.uyari || ('Silindi: ' + r.yol), !!sonuc.uyari);
            await smAktarilanYukle();
          } catch (error) { bildir('Silinemedi: ' + error.message, true); sil.disabled = false; }
        });
        satir.append(sil);
      }
      liste.append(satir);
    });
  }
  async function smAktarilanYukle() {
    try {
      const cevap = await api('/api/seromem/aktarimlar');
      smAktarilan = Array.isArray(cevap.kayitlar) ? cevap.kayitlar : [];
    } catch (error) { smAktarilan = []; }
    smAktarilanCiz();
  }
  function smKart(k, tur, durum) {
    const baslik = String(k.title || k.request || k.subtitle || ('Kayıt #' + (k.id !== undefined ? k.id : ''))).slice(0, 160);
    const metin = smMetin(k);
    const proje = k.project ? String(k.project) : '';
    const zamanDeger = k.created_at || k.created_at_epoch || '';
    const aktarildi = durum === 'aktarildi', gizli = durum === 'gizli';
    const alt = el('div', { class: 'ust-bilgi' });
    if (aktarildi) { alt.append(el('span', { class: 'rozet iyi', text: 'aktarıldı' })); }
    if (gizli) { alt.append(el('span', { class: 'rozet uyari', text: 'gizli' })); }
    if (k.type) { alt.append(el('span', { class: 'rozet', text: String(k.type) })); }
    if (proje) { alt.append(el('span', { class: 'rozet', text: '#' + proje, title: proje })); }
    if (zamanDeger) { alt.append(el('span', { text: zaman(zamanDeger) })); }
    const aktar = el('button', { type: 'button', class: 'ikincil', text: aktarildi ? 'Aktarıldı' : 'Kasaya aktar' });
    aktar.disabled = SALT_OKUNUR || !metin || aktarildi;
    const gizle = el('button', { type: 'button', class: 'ikincil', text: gizli ? 'Geri getir' : 'Gizle',
      title: gizli ? 'Bu kaydı listelere geri getir' : 'Bu kaydı bir daha listeleme' });
    gizle.disabled = SALT_OKUNUR || k.id === undefined;
    const satir = el('li', { class: 'sm-kart' + (gizli ? ' gizli' : '') }, el('strong', { text: baslik }), alt,
      el('div', { class: 'ozet sm-metin', text: metin.slice(0, 600) + (metin.length > 600 ? '…' : '') }),
      el('div', { class: 'gorev-alt' }, aktar, gizle));
    aktar.addEventListener('click', async function () {
      aktar.disabled = gizle.disabled = true;
      try {
        const sonuc = await api('/api/seromem/export-to-vault', { tur: tur, kimlik: k.id, baslik: baslik, metin: metin, proje: proje });
        bildir('Kasaya yazıldı: ' + sonuc.yol);
        await smAktarilanYukle();
        if ($('sm-aktarilan-goster').checked) { aktar.textContent = 'Aktarıldı'; gizle.disabled = false; } else { satir.remove(); }
      } catch (error) { bildir('Aktarılamadı: ' + error.message, true); aktar.disabled = gizle.disabled = false; }
    });
    gizle.addEventListener('click', async function () {
      aktar.disabled = gizle.disabled = true;
      try {
        await api(gizli ? '/api/seromem/gizle-geri' : '/api/seromem/gizle', { tur: tur, kimlik: k.id, baslik: baslik, proje: proje });
        await smAktarilanYukle();
        if (gizli || $('sm-aktarilan-goster').checked) { smListele(); } else { satir.remove(); }
      } catch (error) { bildir('İşlem yapılamadı: ' + error.message, true); aktar.disabled = !metin; gizle.disabled = false; }
    });
    return satir;
  }
  async function canliHafiza() {
    const bu = ++smSira;
    const durum = $('sm-durum');
    smAktarilanYukle();
    let st;
    try { st = await api('/api/seromem/status'); } catch (error) { durum.textContent = 'hata'; durum.className = 'rozet kotu'; return; }
    if (bu !== smSira) { return; }
    const ozet = bosalt($('sm-ozet'));
    if (!st.acik) {
      durum.textContent = st.kurulu ? 'sero-mem çalışmıyor' : 'sero-mem kurulu değil'; durum.className = 'rozet uyari';
      const depo = st.depo || 'https://github.com/BeNKaYS/sero-mem';
      const komut = function (etiket, metin) {
        const dugme = el('button', { type: 'button', class: 'ikincil', text: 'Kopyala' });
        dugme.addEventListener('click', function () {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(metin).then(function () { bildir('Kopyalandı'); }).catch(function () { bildir(metin); });
          } else { bildir(metin); }
        });
        return el('div', { class: 'sm-komut' }, el('span', { class: 'sm-komut-etiket', text: etiket }), el('code', { text: metin }), dugme);
      };
      const baglar = el('div', { class: 'gorev-alt' },
        el('a', { class: 'dugme-bag', href: depo + '#h%C4%B1zl%C4%B1-kurulum', target: '_blank', rel: 'noopener noreferrer', text: 'Hızlı Kurulum (GitHub)' }),
        el('a', { class: 'dugme-bag', href: depo + '/blob/main/KURULUM.md', target: '_blank', rel: 'noopener noreferrer', text: 'Ayrıntılı kurulum' }));
      const kart = st.kurulu
        ? el('li', { class: 'sm-kurulum' }, el('strong', { text: 'sero-mem kurulu görünüyor ama çalışmıyor' }),
            el('p', { class: 'aciklama', text: 'Worker ' + st.port + ' portunda yanıt vermiyor. Terminalde başlat, sonra Yenile\'ye bas.' }),
            komut('Başlat', 'sero-mem web'), komut('Yeniden başlat', 'sero-mem restart'), komut('Durum', 'sero-mem status'), baglar)
        : el('li', { class: 'sm-kurulum' }, el('strong', { text: 'sero-mem bu bilgisayarda kurulu değil' }),
            el('p', { class: 'aciklama', text: 'Canlı Hafıza, ajanların otomatik topladığı gözlemleri gösterir. Terminalde aşağıdaki satırı çalıştır; kurulum yerel Ollama ya da API anahtarı seçtirir, eksik Node ve Bun\'ı kendisi kurar. Bitince Yenile\'ye bas.' }),
            komut('macOS / Linux', 'git clone https://github.com/BeNKaYS/sero-mem.git && cd sero-mem && ./install.sh'),
            komut('Windows', 'git clone https://github.com/BeNKaYS/sero-mem.git && cd sero-mem && install.bat'),
            baglar);
      bosalt($('sm-liste')).append(kart);
      $('sm-not').textContent = '';
      return;
    }
    durum.textContent = 'sero-mem açık · :' + st.port; durum.className = 'rozet iyi';
    const sayilar = st.istatistik && st.istatistik.database && typeof st.istatistik.database === 'object' ? st.istatistik.database : {};
    const sayi = function (...adlar) {
      for (const ad of adlar) { if (typeof sayilar[ad] === 'number') { return sayilar[ad]; } }
      return null;
    };
    [['Gözlem', sayi('observations', 'totalObservations', 'observationCount')], ['Özet', sayi('summaries', 'totalSummaries', 'summaryCount')],
     ['Oturum', sayi('sessions', 'totalSessions', 'sessionCount')]].forEach(function (p) {
      if (p[1] !== null) { ozet.append(el('div', { class: 'kart' }, [el('div', { class: 'etiket', text: p[0] }), el('div', { class: 'deger', text: String(p[1]) })])); }
    });
    if (!smProjeYuklendi) {
      const secim = $('sm-proje');
      smDizi(st.projeler).concat(Array.isArray(st.projeler && st.projeler.projects) ? st.projeler.projects : []).forEach(function (pr) {
        const ad = typeof pr === 'string' ? pr : (pr && (pr.name || pr.project));
        if (ad) { secim.append(el('option', { value: ad, text: ad })); }
      });
      smProjeYuklendi = true;
    }
    await smListele();
  }
  async function smListele() {
    const bu = ++smSira;
    const sorgu = $('sm-ara').value.trim();
    const tur = $('sm-tur').value;
    const proje = $('sm-proje').value;
    const liste = bosalt($('sm-liste'));
    liste.append(el('li', { class: 'bos', text: 'Yükleniyor…' }));
    if (!smAktarilan.length) { await smAktarilanYukle(); }
    let yol = '/api/seromem/' + tur + '?limit=50';
    if (sorgu.length >= 2) { yol = '/api/seromem/search?limit=30&q=' + encodeURIComponent(sorgu); }
    else if (proje) { yol += '&project=' + encodeURIComponent(proje); }
    let cevap;
    try { cevap = await api(yol); } catch (error) { bosalt(liste).append(el('li', { class: 'bos', text: error.message })); return; }
    if (bu !== smSira) { return; }
    bosalt(liste);
    if (!cevap.acik) { liste.append(el('li', { class: 'bos', text: cevap.mesaj })); return; }
    const aramaModu = sorgu.length >= 2;
    let etiketli = [];
    if (aramaModu && cevap.veri && typeof cevap.veri === 'object') {
      (Array.isArray(cevap.veri.observations) ? cevap.veri.observations : []).forEach(function (k) { etiketli.push({ k: k, tur: 'observation' }); });
      (Array.isArray(cevap.veri.sessions) ? cevap.veri.sessions : []).forEach(function (k) { etiketli.push({ k: k, tur: 'summary' }); });
    } else {
      const tek = tur === 'summaries' ? 'summary' : 'observation';
      etiketli = smDizi(cevap.veri).map(function (k) { return { k: k, tur: tek }; });
    }
    const gorulen = smGorulen();
    const hepsini = $('sm-aktarilan-goster').checked;
    const durumu = function (e) { return e.k.id === undefined ? undefined : gorulen.get(smAnahtar(e.tur, e.k.id)); };
    const aktarilmis = function (e) { return durumu(e) !== undefined; };
    const gizlenen = hepsini ? 0 : etiketli.filter(aktarilmis).length;
    const gosterilecek = hepsini ? etiketli : etiketli.filter(function (e) { return !aktarilmis(e); });
    $('sm-not').textContent = gosterilecek.length + ' kayıt' + (gizlenen ? ' · ' + gizlenen + ' aktarılmış/gizli kayıt listelenmedi' : '');
    if (!gosterilecek.length) { liste.append(el('li', { class: 'bos', text: gizlenen ? 'Bu listedeki her şey zaten aktarılmış ya da gizlenmiş.' : 'Kayıt yok.' })); return; }
    gosterilecek.forEach(function (e) { liste.append(smKart(e.k, e.tur, durumu(e))); });
  }
  async function smGonder(yol, dugme) {
    dugme.disabled = true;
    try {
      await api('/api/seromem/push-to-mem', { yol: yol });
      bildir('sero-mem\'e gönderildi: ' + yol);
    } catch (error) { bildir('Gönderilemedi: ' + error.message, true); }
    dugme.disabled = SALT_OKUNUR;
  }

  // --- NAS yedekleme ------------------------------------------------------
  let yedekPol = null, yedekSonAyar = null, yedekAktifTakip = false;
  function yedekPolDurdur() {
    if (yedekPol && typeof clearTimeout === 'function') { clearTimeout(yedekPol); }
    yedekPol = null;
  }
  function yedekBayt(bayt) {
    if (bayt === null || bayt === undefined || isNaN(Number(bayt))) { return '-'; }
    const deger = Number(bayt);
    const birimler = ['B', 'KB', 'MB', 'GB', 'TB'];
    let i = 0, v = deger;
    while (v >= 1024 && i < birimler.length - 1) { v /= 1024; i += 1; }
    return (i === 0 ? Math.round(v) : v.toFixed(1).replace('.', ',')) + ' ' + birimler[i];
  }
  function yedekFormDoldur(ayarlar) {
    if (!ayarlar) { return; }
    const form = $('yedek-form');
    if (!form || !form.elements) { return; }
    ['host', 'port', 'kullanici', 'hedef_yol', 'anahtar_yolu', 'saklama'].forEach(function (k) {
      if (form.elements[k]) { form.elements[k].value = ayarlar[k] === undefined || ayarlar[k] === null ? '' : String(ayarlar[k]); }
    });
  }
  function yedekFormOku() {
    const form = $('yedek-form');
    return {
      host: form.elements.host.value.trim(),
      port: Number(form.elements.port.value || 22),
      kullanici: form.elements.kullanici.value.trim(),
      hedef_yol: form.elements.hedef_yol.value.trim(),
      anahtar_yolu: form.elements.anahtar_yolu.value.trim(),
      saklama: Number(form.elements.saklama.value === '' ? 30 : form.elements.saklama.value)
    };
  }
  function yedekFormDegistiMi() {
    if (!yedekSonAyar) { return false; }
    const mevcut = yedekFormOku();
    return ['host', 'port', 'kullanici', 'hedef_yol', 'anahtar_yolu', 'saklama'].some(function (k) {
      return String(mevcut[k]) !== String(yedekSonAyar[k]);
    });
  }
  function yedekCiz(veri, formuDoldur) {
    const islem = veri.islem || {};
    const calisiyor = !!islem.calisiyor;
    const son = veri.son_yedek || null;
    const rozet = $('yedek-rozet');
    if (calisiyor) { rozet.textContent = 'Yedekleniyor…'; rozet.className = 'rozet uyari'; }
    else if (son && son.durum === 'basarili') { rozet.textContent = 'Hazır · Son yedek başarılı'; rozet.className = 'rozet iyi'; }
    else if (son && son.durum === 'hata') { rozet.textContent = 'Son yedek hatalı'; rozet.className = 'rozet kotu'; }
    else { rozet.textContent = veri.anahtar_var ? 'Hazır' : 'SSH anahtarı gerekli'; rozet.className = 'rozet ' + (veri.anahtar_var ? 'iyi' : 'uyari'); }

    const ozet = bosalt($('yedek-ozet'));
    const sonDurum = son ? (son.durum === 'basarili' ? ['Başarılı', 'iyi'] : ['Hata', 'kotu']) : ['Yok', ''];
    const sonDetay = son ? (zaman(son.bitis || son.baslangic) + (son.sure_sn !== undefined ? ' · ' + son.sure_sn + ' sn' : '')) : 'Henüz yedek alınmadı';
    const snaps = Array.isArray(veri.snapshotlar) ? veri.snapshotlar : [];
    const disk = veri.disk;
    const diskDeger = disk ? yedekBayt(disk.bos_kb * 1024) : '-';
    const diskAlt = disk ? ('Toplam: ' + yedekBayt(disk.toplam_kb * 1024)) : 'Görmek için Bağlantıyı Test Et';
    const aracHazir = veri.araclar && veri.araclar.ssh && veri.araclar.rsync && veri.anahtar_var;
    ozet.append(
      kart('Son yedek', son ? (son.snapshot || '-') : 'Henüz yok', el('span', { class: 'rozet ' + sonDurum[1], text: sonDurum[0] }), null, sonDetay),
      kart('Snapshotlar', String(snaps.length), el('span', { class: 'rozet', text: veri.latest ? 'latest: ' + veri.latest : 'Boş' }), null, 'Saklama limiti: ' + (veri.ayarlar && veri.ayarlar.saklama === 0 ? 'Sınırsız' : ((veri.ayarlar && veri.ayarlar.saklama) || 30))),
      kart('NAS boş alan', diskDeger, el('span', { class: 'rozet', text: (veri.ayarlar && veri.ayarlar.host) || '' }), null, diskAlt),
      kart('SSH & rsync', aracHazir ? 'Hazır' : 'Eksik', el('span', { class: 'rozet ' + (aracHazir ? 'iyi' : 'uyari'), text: veri.anahtar_var ? 'Anahtar bulundu' : 'Anahtar bulunamadı' }), null, 'Kaynak: ' + (veri.kasa_yolu || ''))
    );

    const kutu = $('yedek-durum-kutu');
    kutu.className = 'yedek-durum-kutu' + (calisiyor ? ' calisiyor' : (son && son.durum === 'hata' && !calisiyor ? ' hata' : ''));
    if (calisiyor) {
      kutu.textContent = '[' + (islem.asama || 'calisiyor') + '] ' + (islem.mesaj || 'Yedekleniyor…');
    } else if (son && son.durum === 'hata') {
      kutu.textContent = son.mesaj || son.hata || 'Son yedek başarısız oldu.';
    } else if (son && son.durum === 'basarili') {
      const ek = [];
      if (son.aktarilan_dosya !== null && son.aktarilan_dosya !== undefined) { ek.push(son.aktarilan_dosya + ' dosya aktarıldı'); }
      if (son.aktarilan_bayt !== null && son.aktarilan_bayt !== undefined) { ek.push(yedekBayt(son.aktarilan_bayt)); }
      kutu.textContent = son.mesaj + (ek.length ? ' · ' + ek.join(' · ') : '');
    } else {
      kutu.textContent = 'Henüz NAS yedeği alınmadı. Önce Bağlantıyı Test Et, sonra Şimdi Yedekle düğmesine bas.';
    }

    if (formuDoldur || !yedekSonAyar) { yedekFormDoldur(veri.ayarlar); }
    yedekSonAyar = veri.ayarlar || yedekSonAyar;

    const sListe = bosalt($('yedek-snapshotlar'));
    if (!snaps.length) {
      sListe.append(el('li', { class: 'bos', text: 'Henüz listelenmiş snapshot yok. Bağlantıyı Test Et veya Şimdi Yedekle.' }));
    } else {
      snaps.forEach(function (ad) {
        const guncel = ad === veri.latest;
        sListe.append(el('li', {},
          el('div', { class: 'yedek-satir' },
            el('code', { text: ad }),
            guncel ? el('span', { class: 'rozet iyi', text: 'latest' }) : el('span', { class: 'rozet', text: 'snapshot' }))));
      });
    }

    const haric = bosalt($('yedek-haric'));
    haric.append(document.createTextNode('Hariç tutulan geçici/kilit dosyaları: '));
    (veri.haric_tutulanlar || []).forEach(function (p, i) {
      if (i > 0) { haric.append(document.createTextNode(', ')); }
      haric.append(el('code', { text: p }));
    });

    const gListe = bosalt($('yedek-gecmis'));
    const gecmis = Array.isArray(veri.gecmis) ? veri.gecmis : [];
    if (!gecmis.length) {
      gListe.append(el('li', { class: 'bos', text: 'Henüz kayıtlı yedekleme işlemi yok.' }));
    } else {
      gecmis.forEach(function (r) {
        const iyi = r.durum === 'basarili';
        const bilgi = el('div', { class: 'ust-bilgi' },
          el('span', { class: 'rozet ' + (iyi ? 'iyi' : 'kotu'), text: iyi ? 'başarılı' : 'hata' }),
          el('span', { text: zaman(r.bitis || r.baslangic) }),
          r.sure_sn !== undefined ? el('span', { text: r.sure_sn + ' sn' }) : null,
          r.aktarilan_bayt !== null && r.aktarilan_bayt !== undefined ? el('span', { text: yedekBayt(r.aktarilan_bayt) }) : null);
        gListe.append(el('li', {},
          el('div', { class: 'yedek-satir' }, el('strong', { text: r.snapshot || 'Yedek' }), bilgi),
          el('div', { class: 'aciklama', text: r.mesaj || r.hata || '' })));
      });
    }

    const kilitli = SALT_OKUNUR || calisiyor;
    $('yedek-baslat').disabled = kilitli;
    $('yedek-test-ust').disabled = kilitli;
    $('yedek-test-btn').disabled = kilitli;
    $('yedek-kaydet-btn').disabled = kilitli;

    if (calisiyor) {
      yedekAktifTakip = true;
      yedekPolDurdur();
      if (typeof setTimeout === 'function') {
        yedekPol = setTimeout(function () { yedek(false); }, 1200);
      }
    } else if (yedekAktifTakip) {
      yedekAktifTakip = false;
      yedekPolDurdur();
      if (son) { bildir(son.mesaj || 'Yedekleme bitti', son.durum !== 'basarili'); }
    }
  }
  async function yedek(formuDoldur) {
    const veri = await api('/api/yedek');
    yedekCiz(veri, formuDoldur !== false);
  }
  async function yedekAyarKaydet(event) {
    event.preventDefault();
    const dugme = $('yedek-kaydet-btn');
    dugme.disabled = true;
    try {
      const veri = await api('/api/yedek/ayarlar', yedekFormOku());
      yedekCiz(veri, true);
      bildir('NAS ayarları kaydedildi.');
    } catch (error) { bildir('Kaydedilemedi: ' + error.message, true); dugme.disabled = SALT_OKUNUR; }
  }
  async function yedekTestEt() {
    $('yedek-test-ust').disabled = $('yedek-test-btn').disabled = true;
    $('yedek-durum-kutu').className = 'yedek-durum-kutu calisiyor';
    $('yedek-durum-kutu').textContent = 'NAS SSH bağlantısı ve yazma izni test ediliyor…';
    try {
      const sonuc = await api('/api/yedek/test', yedekFormOku());
      bildir(sonuc.mesaj);
      await yedek(false);
    } catch (error) {
      $('yedek-durum-kutu').className = 'yedek-durum-kutu hata';
      $('yedek-durum-kutu').textContent = 'Test başarısız: ' + error.message;
      bildir('Test başarısız: ' + error.message, true);
      $('yedek-test-ust').disabled = $('yedek-test-btn').disabled = SALT_OKUNUR;
    }
  }
  async function yedekBaslat() {
    $('yedek-baslat').disabled = true;
    try {
      if (yedekFormDegistiMi()) {
        await api('/api/yedek/ayarlar', yedekFormOku());
      }
      await api('/api/yedek/baslat', {});
      yedekAktifTakip = true;
      bildir('NAS yedekleme başlatıldı…');
      await yedek(false);
    } catch (error) {
      bildir('Başlatılamadı: ' + error.message, true);
      $('yedek-baslat').disabled = SALT_OKUNUR;
    }
  }

  // --- gezinme ------------------------------------------------------------
  const YUKLE = { kokpit: kokpit, gorevler: gorevler, graf: graf, 'gozden-gecir': gozgecir, arama: null, makbuzlar: makbuzlar, hafiza: hafiza, 'canli-hafiza': canliHafiza, yedek: yedek, guncelleme: guncelleme, yardim: null };
  function goster() {
    let ad = window.location.hash.replace('#', '');
    if (!(ad in YUKLE)) { ad = 'kokpit'; }
    if (ad !== 'gozden-gecir') {
      sonGozdenYukleme += 1;
      sonGozdenOnizleme += 1;
    }
    if (ad !== 'yedek') { yedekPolDurdur(); }
    document.querySelectorAll('.gorunum').forEach(function (g) { g.hidden = g.id !== 'gorunum-' + ad; });
    document.querySelectorAll('.yan nav a').forEach(function (a) { a.classList.toggle('secili', a.dataset.gorunum === ad); });
    if (YUKLE[ad]) { YUKLE[ad]().catch(function (error) { bildir(error.message, true); }); }
    if (bekleyenOdak && ad === 'arama') { bekleyenOdak = false; $('arama-sorgu').focus(); }
  }
  let bekleyenOdak = false;
  function aramaKisayolu(e) {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented) { return; }
    const t = e.target;
    if (t && (/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || t.isContentEditable)) { return; }
    if (document.querySelector('dialog[open]')) { return; }
    e.preventDefault();
    if (window.location.hash === '#arama') { $('arama-sorgu').focus(); return; }
    bekleyenOdak = true;
    window.location.hash = '#arama';
  }
  async function esitle() {
    const dugme = $('esitle'); dugme.disabled = true;
    try {
      const sonuc = await api('/api/esitle', {});
      bildir('Eşitleme ' + (ESITLEME[sonuc.durum] || sonuc.durum) + ' (' + (sonuc.dizinlenen ?? 0) + ' kaynak, ' +
        sonuc.cakisma + ' çakışma)', sonuc.durum === 'conflict');
      goster();
    } catch (error) { bildir('Eşitlenemedi: ' + error.message, true); }
    dugme.disabled = SALT_OKUNUR;
  }
  async function kapat() {
    if (!window.confirm('Web sunucusu kapatılsın mı?')) { return; }
    try { await api('/api/kapat', {}); } catch (error) { bildir(error.message, true); return; }
    document.body.append(el('div', { class: 'kapandi', text: 'Sunucu kapandı. Yeniden açmak için: serobeyinn.py web ac' }));
  }
  let sonEtkinlik = 0;
  function etkinlik() {
    const simdi = Date.now();
    if (simdi - sonEtkinlik < 60000) { return; }
    sonEtkinlik = simdi;
    api('/api/etkinlik', {}).catch(function () {});
  }

  function baslikUygula(yeni) {
    const metin = (yeni && String(yeni).trim()) || 'SeroBeyinn Web';
    $('marka-baslik').textContent = metin;
    document.title = metin;
  }
  function markaDuzenleAc() {
    if (SALT_OKUNUR) { return; }
    $('marka-satir').hidden = true;
    $('marka-form').hidden = false;
    const girdi = $('marka-girdi');
    girdi.value = $('marka-baslik').textContent;
    girdi.focus();
    girdi.select();
  }
  function markaDuzenleKapat() {
    $('marka-form').hidden = true;
    $('marka-satir').hidden = false;
  }
  async function markaKaydet(event) {
    event.preventDefault();
    const dugme = $('marka-form').querySelector('button[type="submit"]');
    dugme.disabled = true;
    try {
      const sonuc = await api('/api/ayarlar', { baslik: $('marka-girdi').value });
      baslikUygula(sonuc.baslik);
      markaDuzenleKapat();
      bildir('Başlık güncellendi: ' + sonuc.baslik);
    } catch (error) { bildir('Başlık kaydedilemedi: ' + error.message, true); }
    dugme.disabled = false;
  }

  document.addEventListener('DOMContentLoaded', function () {
    $('mod-rozeti').textContent = SALT_OKUNUR ? 'Salt okunur' : 'Yazma açık';
    $('mod-rozeti').classList.add(SALT_OKUNUR ? 'iyi' : 'uyari');
    $('esitle').disabled = SALT_OKUNUR;
    $('sikistir').disabled = SALT_OKUNUR;
    $('yeni-gorev').hidden = SALT_OKUNUR;
    $('marka-duzenle').hidden = SALT_OKUNUR;
    $('marka-duzenle').addEventListener('click', markaDuzenleAc);
    $('marka-baslik').addEventListener('dblclick', markaDuzenleAc);
    $('marka-iptal').addEventListener('click', markaDuzenleKapat);
    $('marka-form').addEventListener('submit', markaKaydet);
    $('marka-girdi').addEventListener('keydown', function (e) { if (e.key === 'Escape') { markaDuzenleKapat(); } });
    $('kokpit-hizli-gorev').hidden = SALT_OKUNUR;
    $('esitle').addEventListener('click', esitle);
    $('kapat').addEventListener('click', kapat);
    $('sikistir').addEventListener('click', sikistir);
    $('yeni-gorev').addEventListener('submit', gorevOlustur);
    $('kokpit-hizli-gorev').addEventListener('submit', kokpitHizliGorev);
    $('kokpit-arama').addEventListener('submit', kokpitAramaGit);
    $('kokpit-yenile').addEventListener('click', kokpit);
    const DEV_QR = {
      wa: [0x1fc437f, 0x1048b41, 0x175245d, 0x174935d, 0x174935d, 0x1047641, 0x1fd557f, 0x12a00, 0x1df1cc4, 0x191b4c1,
        0xed7467, 0x12ada02, 0x13f7e6b, 0x9964c9, 0x135c4a7, 0xe139d2, 0x146cff8, 0x14f1b, 0x1fdd35b, 0x1056f1b,
        0x175edf8, 0x174843c, 0x1750711, 0x1057b5a, 0x1fd8fe3],
      mail: [0x1fcee7f, 0x1047f41, 0x175305d, 0x174665d, 0x174ee5d, 0x104ea41, 0x1fd557f, 0x1df00, 0x1df79c4, 0x1888d4f,
        0x345d7f, 0x11ae8c0, 0x15e62c1, 0x29d9c7, 0x1670467, 0x923960, 0x1645bfa, 0x19713, 0x1fd1757, 0x1053d11,
        0x17559f2, 0x1741b14, 0x1755639, 0x1055fba, 0x1fdfbcb]
    };
    function devQrCiz(tur) {
      const tuval = $('dev-qr');
      const ctx = tuval.getContext('2d');
      const satirlar = DEV_QR[tur] || DEV_QR.wa;
      const n = satirlar.length, pad = 2, hucre = 4;
      tuval.width = (n + pad * 2) * hucre;
      tuval.height = (n + pad * 2) * hucre;
      ctx.fillStyle = '#0a0a0a';
      ctx.fillRect(0, 0, tuval.width, tuval.height);
      ctx.fillStyle = '#00ff41';
      satirlar.forEach(function (satir, r) {
        for (let c = 0; c < n; c += 1) {
          if ((satir >>> (n - 1 - c)) & 1) { ctx.fillRect((c + pad) * hucre, (r + pad) * hucre, hucre, hucre); }
        }
      });
      $('dev-qr-etiket').textContent = tur === 'mail' ? 'E-posta QR' : 'WhatsApp QR';
      document.querySelectorAll('.dev-qr-tab').forEach(function (b) { b.classList.toggle('secili', b.dataset.qr === tur); });
    }
    $('gelistirici-ac').addEventListener('click', function () {
      const modal = $('gelistirici-modal');
      modal.querySelectorAll('.dev-dolgu').forEach(function (b) { b.style.width = '0%'; });
      modal.showModal();
      devQrCiz('wa');
      setTimeout(function () {
        modal.querySelectorAll('.dev-dolgu').forEach(function (b) { b.style.width = (b.dataset.pct || 0) + '%'; });
      }, 120);
    });
    document.querySelectorAll('.dev-qr-tab').forEach(function (b) {
      b.addEventListener('click', function () { devQrCiz(b.dataset.qr); });
    });
    $('gelistirici-kapat').addEventListener('click', function () { $('gelistirici-modal').close(); });
    $('gelistirici-modal').addEventListener('click', function (e) {
      if (e.target === $('gelistirici-modal')) { $('gelistirici-modal').close(); }
    });
    document.querySelectorAll('#gelistirici-modal [data-kopyala]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        const deger = btn.dataset.kopyala;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(deger).then(function () { bildir('Kopyalandı: ' + deger); })
            .catch(function () { bildir(deger); });
        } else { bildir(deger); }
      });
    });
    $('gozden-yenile').addEventListener('click', gozgecir);
    $('arama-formu').addEventListener('submit', ara);
    $('arama-temizle').addEventListener('click', function () {
      $('arama-sorgu').value = '';
      $('arama-durum').textContent = '';
      bosalt($('arama-sonuclari')).append(el('li', { class: 'bos', text: 'En az 2 harf yazıp Ara düğmesine bas.' }));
      $('onizleme-baslik').textContent = 'Önizleme';
      $('onizleme-meta').textContent = '';
      $('onizleme').textContent = 'Bir sonuç seçin…';
      $('arama-sorgu').focus();
    });
    $('graf-yenile').addEventListener('click', graf);
    $('graf-mod').addEventListener('click', function () {
      grafMod = grafMod === 'beyin' ? 'serbest' : 'beyin';
      if (aktifGraf && aktifGraf.ham) { grafBaslat(aktifGraf.ham); } else { graf(); }
    });
    $('graf-ortala').addEventListener('click', function () {
      if (!aktifGraf) { return; }
      aktifGraf.olcek = 1; aktifGraf.panX = 0; aktifGraf.panY = 0;
    });
    document.querySelectorAll('#graf-lejant .graf-filtre').forEach(function (btn) {
      btn.addEventListener('click', function () {
        if (!aktifGraf) { return; }
        const tur = btn.dataset.tur;
        aktifGraf.seciliTur = aktifGraf.seciliTur === tur ? null : tur;
        if (aktifGraf.seciliTur) { grafSec(aktifGraf, null); }
        grafFiltreGuncelle();
      });
    });
    $('proje-filtre').addEventListener('change', panoyuCiz);
    $('sorumlu-filtre').addEventListener('change', panoyuCiz);
    $('gorev-ara').addEventListener('input', panoyuCiz);
    $('gorev-kapali-goster').addEventListener('click', function () {
      gorevKapaliGoster = !gorevKapaliGoster;
      panoyuCiz();
    });
    $('gorev-detay-kapat').addEventListener('click', function () { $('gorev-detay').hidden = true; });
    $('makbuz-ara').addEventListener('input', makbuzListesiniCiz);
    $('makbuz-yenile').addEventListener('click', makbuzlar);
    $('hafiza-yenile').addEventListener('click', hafiza);
    $('sm-yenile').addEventListener('click', async function () { await smAktarilanYukle(); canliHafiza(); });
    $('sm-tur').addEventListener('change', smListele);
    $('sm-proje').addEventListener('change', smListele);
    $('sm-aktarilan-goster').addEventListener('change', smListele);
    $('sm-ara').addEventListener('input', function () { clearTimeout(smZamanlayici); smZamanlayici = setTimeout(smListele, 350); });
    $('guncelleme-kaynak').addEventListener('change', guncellemeKaynakDegisti);
    $('guncelleme-kontrol').addEventListener('click', guncellemeKontrolEt);
    $('guncelleme-uygula').addEventListener('click', guncellemeUygula);
    $('yedek-yenile').addEventListener('click', function () { yedek(true); });
    $('yedek-test-ust').addEventListener('click', yedekTestEt);
    $('yedek-test-btn').addEventListener('click', yedekTestEt);
    $('yedek-baslat').addEventListener('click', yedekBaslat);
    $('yedek-form').addEventListener('submit', yedekAyarKaydet);
    $('yedek-baslat').disabled = SALT_OKUNUR;
    $('yedek-test-ust').disabled = SALT_OKUNUR;
    $('yedek-test-btn').disabled = SALT_OKUNUR;
    $('yedek-kaydet-btn').disabled = SALT_OKUNUR;
    ['keydown', 'pointerdown', 'wheel'].forEach(function (name) { window.addEventListener(name, etkinlik, { passive: true }); });
    window.addEventListener('hashchange', goster);
    document.addEventListener('keydown', aramaKisayolu);
    api('/api/durum').then(function (d) {
      if (d.baslik) { baslikUygula(d.baslik); }
      $('kasa-adi').textContent = d.kasa + (d.surum ? ' · v' + d.surum : '');
      $('bosta-notu').textContent = d.bosta_kapanma_dk + ' dakika kullanılmazsa kapanır.';
    }).catch(function () {});
    goster();
  });
})();
"""

_INDEX = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="serobeyinn-csrf" content="{csrf}">
<meta name="serobeyinn-salt-okunur" content="{read_only}">
<title>SeroBeyinn Web</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="/app.css">
<script src="/app.js" defer></script>
</head>
<body>
<div class="kabuk">
  <aside class="yan">
    <div class="marka"><span class="limon" aria-hidden="true">🧠</span><div class="marka-govde"><div id="marka-satir" class="marka-satir"><strong id="marka-baslik">SeroBeyinn Web</strong><button id="marka-duzenle" type="button" class="marka-duzenle" title="Başlığı düzenle" aria-label="Başlığı düzenle">✎</button></div><form id="marka-form" class="marka-form" hidden><input id="marka-girdi" type="text" maxlength="60" aria-label="Başlık" placeholder="SeroBeyinn Web"><button type="submit">Kaydet</button><button id="marka-iptal" type="button" class="ikincil">Vazgeç</button></form><small id="kasa-adi"></small></div></div>
    <nav aria-label="Bölümler">
      <span class="nav-etiket">Çalışma</span>
      <a href="#kokpit" data-gorunum="kokpit">Kokpit</a>
      <a href="#gorevler" data-gorunum="gorevler">Görevler</a>
      <a href="#gozden-gecir" data-gorunum="gozden-gecir">Gözden geçir</a>
      <span class="nav-etiket">Keşfet</span>
      <a href="#arama" data-gorunum="arama">Arama<kbd class="nav-kisayol" title="Aramaya git">/</kbd></a>
      <a href="#graf" data-gorunum="graf">Graf</a>
      <a href="#canli-hafiza" data-gorunum="canli-hafiza" title="sero-mem canlı hafıza köprüsü">Canlı Hafıza</a>
      <a href="#makbuzlar" data-gorunum="makbuzlar" title="İşlem Kayıtları (Receipts)">Kayıtlar</a>
      <span class="nav-etiket">Sistem</span>
      <a href="#hafiza" data-gorunum="hafiza">Hafıza</a>
      <a href="#yedek" data-gorunum="yedek">NAS Yedek</a>
      <a href="#guncelleme" data-gorunum="guncelleme">Güncelleme</a>
      <a href="#yardim" data-gorunum="yardim">Yardım</a>
    </nav>
    <div class="alt">
      <span id="mod-rozeti" class="rozet"></span>
      <button id="esitle" type="button">Eşitle</button>
      <button id="kapat" type="button" class="ikincil">Sunucuyu kapat</button>
      <small id="bosta-notu" class="aciklama"></small>
    </div>
  </aside>
  <main>
    <section id="gorunum-kokpit" class="gorunum">
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Kokpit</h1>
          <span id="kokpit-zaman" class="ust-bilgi"></span>
        </div>
        <div class="kokpit-ust-sag">
          <form id="kokpit-arama" class="kokpit-arama" autocomplete="off">
            <input id="kokpit-arama-sorgu" type="search" maxlength="200" placeholder="Kasada hızlı ara…" aria-label="Kasada hızlı ara">
            <button type="submit" class="ikincil">Ara</button>
          </form>
          <button id="kokpit-yenile" type="button" class="ikincil">Yenile</button>
          <a href="#yardim" class="dugme-bag">Yardım</a>
          <button id="gelistirici-ac" type="button" class="gelistirici-btn" title="Geliştirici Profil Kartını Görüntüle">&gt;_ BeNKaYS</button>
        </div>
      </div>
      <p class="aciklama">Sistem sağlığı, odak görevler, hafıza doluluğu ve son kayıtlar. Kartlara tıklayarak ilgili bölüme geçebilirsin.</p>
      <div id="kokpit-kartlar" class="izgara"></div>
      <div class="kokpit-ikili">
        <div class="kokpit-sutun">
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Odak görevler</h2>
              <a href="#gorevler">Tüm görevler</a>
            </div>
            <form id="kokpit-hizli-gorev" class="hizli-form" autocomplete="off">
              <input name="baslik" required maxlength="160" placeholder="Hızlı görev ekle (Enter)…" aria-label="Hızlı görev başlığı">
              <button type="submit">Ekle</button>
            </form>
            <ul id="kokpit-odak-gorevler" class="liste"></ul>
          </div>
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Dikkat bekleyenler</h2>
              <a href="#gozden-gecir">Gözden geçir</a>
            </div>
            <div id="kokpit-dikkat" class="dikkat-izgara"></div>
          </div>
        </div>
        <div class="kokpit-sutun">
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Hafıza durumu</h2>
              <a href="#hafiza">Hafızayı yönet</a>
            </div>
            <ul id="kokpit-hafiza-liste" class="liste"></ul>
            <div id="kokpit-hafiza-alt" class="hafiza-alt"></div>
          </div>
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Son kayıtlar</h2>
              <a href="#makbuzlar">Tüm kayıtlar</a>
            </div>
            <ul id="kokpit-makbuzlar" class="liste"></ul>
          </div>
        </div>
      </div>
    </section>
    <section id="gorunum-gorevler" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Görevler</h1>
          <div id="gorev-ozet" class="gorev-ozet-serit"></div>
        </div>
        <div class="kokpit-ust-sag">
          <button id="gorev-kapali-goster" type="button" class="ikincil">Kapalıları göster</button>
        </div>
      </div>
      <p class="aciklama">Kartları sütunlar arasında sürükleyip bırakabilir veya başlığına tıklayarak tam notu açabilirsin.</p>
      <form id="yeni-gorev" class="form" autocomplete="off">
        <label>Başlık<input name="baslik" required maxlength="160" placeholder="Ne yapılacak?"></label>
        <label>Sorumlu<input name="sorumlu" required maxlength="80" value="ben" placeholder="ör. ben"></label>
        <label>Proje<input name="proje" maxlength="80" list="proje-onerileri" placeholder="Proje adı (klasör yolu değil)"></label>
        <label>Durum<select name="durum" id="yeni-durum"></select></label>
        <label class="genis">Açıklama<textarea name="aciklama" rows="2" maxlength="4000" placeholder="Kısa detay veya not…"></textarea></label>
        <div><button type="submit">Görev oluştur</button></div>
      </form>
      <datalist id="proje-onerileri"></datalist>
      <div class="gorev-arac">
        <input id="gorev-ara" type="search" maxlength="120" placeholder="Görevlerde ara…" aria-label="Görevlerde ara">
        <label>Proje <select id="proje-filtre"></select></label>
        <label>Sorumlu <select id="sorumlu-filtre"></select></label>
        <span id="gorev-notu" class="aciklama"></span>
      </div>
      <div id="gorev-detay" class="gorev-detay" hidden>
        <div class="bolum-baslik">
          <div>
            <h2 id="gorev-detay-baslik">Görev detayı</h2>
            <div id="gorev-detay-meta" class="ust-bilgi"></div>
          </div>
          <button id="gorev-detay-kapat" type="button" class="ikincil">Kapat</button>
        </div>
        <pre id="gorev-detay-metin" class="onizleme"></pre>
      </div>
      <div id="gorev-pano" class="pano"></div>
    </section>
    <section id="gorunum-gozden-gecir" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Gözden geçir</h1>
          <div id="gozden-ozet" class="gorev-ozet-serit"></div>
        </div>
        <div class="kokpit-ust-sag">
          <button id="gozden-yenile" type="button" class="ikincil">Yenile</button>
        </div>
      </div>
      <p class="aciklama">Unutulmuş işleri, biriken gelen kutusunu ve yarım kalan taslakları görmek için özet rapor. Bir öğeye tıklayınca sağda içeriği açılır.</p>
      <div class="ikili">
        <div class="gozden-sol">
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Gelen kutusu</h2>
              <span id="gozden-sayi-inbox" class="rozet">0</span>
            </div>
            <p class="sutun-aciklama">000-Inbox altında sınıflandırılmayı bekleyen notlar</p>
            <div id="gozden-inbox"></div>
          </div>
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Bayat konular</h2>
              <span id="gozden-sayi-konular" class="rozet">0</span>
            </div>
            <p class="sutun-aciklama">Threads içinde uzun süredir güncellenmeyen açık başlıklar</p>
            <ul id="gozden-konular" class="liste"></ul>
          </div>
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Bayat görevler</h2>
              <span id="gozden-sayi-gorevler" class="rozet">0</span>
            </div>
            <p class="sutun-aciklama">Açık kalıp uzun süredir hareket görmeyen görevler</p>
            <div id="gozden-gorevler"></div>
          </div>
          <div class="kokpit-bolum">
            <div class="bolum-baslik">
              <h2>Taslak notlar</h2>
              <span id="gozden-sayi-taslaklar" class="rozet">0</span>
            </div>
            <p class="sutun-aciklama">Henüz tamamlanmamış (taslak/draft) durumdaki notlar</p>
            <ul id="gozden-taslaklar" class="liste"></ul>
          </div>
        </div>
        <div class="gozden-sag">
          <div class="kokpit-bolum">
            <h2 id="gozden-onizleme-baslik">Önizleme</h2>
            <div id="gozden-onizleme" class="onizleme md-okuma"><p class="bos">Kayıt seçin…</p></div>
          </div>
        </div>
      </div>
    </section>
    <section id="gorunum-arama" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Arama</h1>
          <span id="arama-durum" class="rozet"></span>
        </div>
      </div>
      <p class="aciklama">Ajanların gördüğü dizinde arar: gizli, güvenilmeyen ve hassas klasördeki notlar sonuçlara girmez.</p>
      <div class="kokpit-bolum arama-panel">
        <form id="arama-formu" class="arama-kutu" autocomplete="off">
          <input id="arama-sorgu" type="search" maxlength="200" placeholder="Not, görev veya kavram ara…" aria-label="Arama">
          <button type="submit">Ara</button>
          <button id="arama-temizle" type="button" class="ikincil">Temizle</button>
        </form>
      </div>
      <div class="ikili">
        <div>
          <ul id="arama-sonuclari" class="liste">
            <li class="bos">En az 2 harf yazıp Ara düğmesine bas.</li>
          </ul>
        </div>
        <div class="gozden-sag">
          <div class="kokpit-bolum">
            <h2 id="onizleme-baslik">Önizleme</h2>
            <div id="onizleme-meta" class="ust-bilgi"></div>
            <div id="onizleme" class="onizleme md-okuma"><p class="bos">Bir sonuç seçin…</p></div>
          </div>
        </div>
      </div>
    </section>
    <section id="gorunum-makbuzlar" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>İşlem Kayıtları (Receipts)</h1>
          <span id="makbuz-sayac" class="rozet"></span>
        </div>
        <button id="makbuz-yenile" type="button" class="ikincil">Yenile</button>
      </div>
      <p id="makbuz-notu" class="aciklama"></p>
      <div id="makbuz-ozet" class="izgara"></div>
      <div class="arac-cubugu">
        <input id="makbuz-ara" type="search" maxlength="160" placeholder="Özet veya dosya yolunda filtrele…" aria-label="İşlem kayıtlarında ara">
      </div>
      <div id="makbuz-listesi"></div>
    </section>
    <section id="gorunum-hafiza" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Hafıza</h1>
          <span id="hafiza-notu" class="rozet"></span>
        </div>
        <button id="hafiza-yenile" type="button" class="ikincil">Yenile</button>
      </div>
      <details class="hafiza-rehber" open>
        <summary>Hafıza (Companion) nedir ve nasıl çalışır?</summary>
        <p>SeroBeyinn, yeni bir AI sohbeti açtığında seni, kurallarını ve önceki oturumda yarım kalan işleri hatırlamak için bu klasördeki çekirdek Markdown dosyalarını okur. Soldaki herhangi bir dosyaya tıklayarak AI ajanlarının hakkında ne gördüğünü sağ panelde okuyabilirsin.</p>
        <ul>
          <li><strong>Core.md:</strong> Kimlik, çalışma tarzın ve kalıcı temel bağlam.</li>
          <li><strong>Kurallar.md:</strong> Ajanların her oturumda uyması gereken kişisel kurallar.</li>
          <li><strong>Last-Session.md:</strong> Son oturumların özeti ve devir notları (karakter limitlidir).</li>
          <li><strong>Threads.md:</strong> Açık kalan konular ve devam eden iş takibi (karakter limitlidir).</li>
          <li><strong>Sıkıştır (companion-compact):</strong> Limit dolduğunda eski oturum/konu girdilerini hiçbir şeyi silmeden özel arşive taşır; böylece açılış bağlamı hızlı ve temiz kalır.</li>
        </ul>
      </details>
      <div id="hafiza-ozet" class="izgara"></div>
      <div class="ikili">
        <div>
          <div class="kokpit-bolum">
            <h2>Sınır takipli dosyalar</h2>
            <p class="sutun-aciklama">Oturum açılışında otomatik okunan ve boyut sınırı izlenen dosyalar</p>
            <ul id="hafiza-listesi" class="liste"></ul>
            <div class="hafiza-aksiyon">
              <button id="sikistir" type="button">Sıkıştır</button>
              <span id="hafiza-sikistir-not" class="aciklama"></span>
            </div>
          </div>
          <div class="kokpit-bolum">
            <h2>Çekirdek hafıza dosyaları</h2>
            <p class="sutun-aciklama">Tıklayarak sağ panelde okunabilir (salt okunur önizleme)</p>
            <ul id="hafiza-cekirdek" class="liste"></ul>
          </div>
        </div>
        <div class="gozden-sag">
          <div class="kokpit-bolum">
            <h2 id="hafiza-onizleme-baslik">Önizleme</h2>
            <div id="hafiza-onizleme-meta" class="ust-bilgi"></div>
            <div id="hafiza-onizleme" class="onizleme md-okuma"><p class="bos">Okumak için soldan bir hafıza dosyası seç…</p></div>
          </div>
        </div>
      </div>
    </section>
    <section id="gorunum-graf" class="gorunum" hidden>
      <h1>Graf</h1>
      <p class="aciklama">Vault'taki Markdown notları iki yarımküreli beyin haritasında dağılır. Bir düğüme tıklayınca sağda notun içeriği açılır; sürükleyerek gezin, tekerlekle yakınlaştır.</p>
      <div class="graf-ikili">
        <div>
          <div class="arac-cubugu">
            <button id="graf-yenile" type="button" class="ikincil">Yenile</button>
            <button id="graf-mod" type="button" class="ikincil">Mod: Beyin</button>
            <button id="graf-ortala" type="button" class="ikincil">Ortala</button>
            <span id="graf-notu" class="aciklama"></span>
            <span id="graf-lejant" class="graf-lejant" role="group" aria-label="Modül seçimi">
              <button type="button" class="graf-filtre" data-tur="knowledge" aria-pressed="false"><i class="n-knowledge"></i>Bilgi</button>
              <button type="button" class="graf-filtre" data-tur="tasks" aria-pressed="false"><i class="n-tasks"></i>Görevler</button>
              <button type="button" class="graf-filtre" data-tur="daily" aria-pressed="false"><i class="n-daily"></i>Günlük</button>
              <button type="button" class="graf-filtre" data-tur="companion" aria-pressed="false"><i class="n-companion"></i>Hafıza</button>
              <button type="button" class="graf-filtre" data-tur="diger" aria-pressed="false"><i class="n-diger"></i>Diğer</button>
            </span>
          </div>
          <div class="graf-kutu"><canvas id="graf-tuval" aria-label="Not bağlantı grafiği"></canvas></div>
        </div>
        <aside class="graf-sag">
          <div id="graf-secim" class="kart" hidden></div>
          <div id="graf-icerik" class="onizleme md-okuma"><p class="bos">Bir nota tıklayın…</p></div>
        </aside>
      </div>
    </section>
    <section id="gorunum-canli-hafiza" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Canlı Hafıza</h1>
          <span id="sm-durum" class="rozet">…</span>
        </div>
        <button id="sm-yenile" type="button" class="ikincil">Yenile</button>
      </div>
      <p class="aciklama">sero-mem işçisinin gözlem ve özetleri. Bir karta tıklayıp <strong>Kasaya aktar</strong> dersen <code>knowledge/sero-mem/</code> altına not olarak yazılır. Ters yön: Graf'ta bir not seçip <strong>sero-mem'e gönder</strong>.</p>
      <div id="sm-ozet" class="izgara"></div>
      <div class="kokpit-bolum sm-aktarilan-kutu">
        <div class="bolum-baslik"><h2>Kasaya aktarılanlar</h2><span id="sm-aktarilan-sayac" class="rozet">0</span></div>
        <ul id="sm-aktarilan" class="liste"></ul>
      </div>
      <div class="arac-cubugu">
        <select id="sm-tur" aria-label="Kayıt türü"><option value="observations">Gözlemler</option><option value="summaries">Özetler</option></select>
        <select id="sm-proje" aria-label="Proje"><option value="">Tüm projeler</option></select>
        <input id="sm-ara" type="search" maxlength="200" placeholder="sero-mem'de ara (en az 2 harf)…" aria-label="sero-mem'de ara">
        <label class="sm-secenek"><input id="sm-aktarilan-goster" type="checkbox"> Aktarılan/gizlileri de göster</label>
        <span id="sm-not" class="aciklama"></span>
      </div>
      <ul id="sm-liste" class="liste"></ul>
    </section>
    <section id="gorunum-yedek" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>NAS Yedek</h1>
          <span id="yedek-rozet" class="rozet">…</span>
        </div>
        <div class="kokpit-ust-sag">
          <button id="yedek-yenile" type="button" class="ikincil">Yenile</button>
          <button id="yedek-test-ust" type="button" class="ikincil">Bağlantıyı Test Et</button>
          <button id="yedek-baslat" type="button">Şimdi Yedekle</button>
        </div>
      </div>
      <p class="aciklama">SeroBeyinn kasasını SSH + <code>rsync --link-dest</code> ile NAS üzerinde tarihli snapshot klasörlerine yedekler. Değişmeyen dosyalar hardlink ile yer kaplamaz; parola saklanmaz, yalnız bu düğmeye bastığında NAS'a bağlanır.</p>
      <div id="yedek-ozet" class="izgara"></div>
      <div id="yedek-durum-kutu" class="yedek-durum-kutu">Durum yükleniyor…</div>
      <div class="kokpit-ikili">
        <div class="kokpit-sutun">
          <div class="kokpit-bolum">
            <h2>NAS Bağlantı Ayarları</h2>
            <p class="sutun-aciklama">Ayarlar makine-yerel <code>state/web/nas-backup.json</code> dosyasında (0600) tutulur; kasaya veya Git'e yazılmaz.</p>
            <form id="yedek-form" class="form" autocomplete="off">
              <label>NAS IP / Host<input name="host" required maxlength="253" placeholder="192.168.1.126"></label>
              <label>SSH Port<input name="port" type="number" min="1" max="65535" required value="9222"></label>
              <label>SSH Kullanıcı<input name="kullanici" required maxlength="64" placeholder="benkays"></label>
              <label>Saklama adedi (0 = sınırsız)<input name="saklama" type="number" min="0" max="365" required value="30"></label>
              <label class="genis">NAS Hedef Klasörü<input name="hedef_yol" required maxlength="240" placeholder="/Volume1/SeroBeyinn"></label>
              <label class="genis">SSH Anahtar Yolu<input name="anahtar_yolu" maxlength="240" placeholder="~/.ssh/serobeyinn_nas_ed25519"></label>
              <div class="arac-cubugu">
                <button id="yedek-kaydet-btn" type="submit">Ayarları Kaydet</button>
                <button id="yedek-test-btn" type="button" class="ikincil">Bağlantıyı Test Et</button>
              </div>
            </form>
          </div>
          <div class="kokpit-bolum">
            <h2>Son İşlemler</h2>
            <ul id="yedek-gecmis" class="liste"></ul>
          </div>
        </div>
        <div class="kokpit-sutun">
          <div class="kokpit-bolum">
            <h2>NAS'taki Snapshotlar</h2>
            <p class="sutun-aciklama">Her klasör tam ve doğrudan gezilebilir bir kasa kopyasıdır (<code>snapshots/YYYY-AA-GG_SS-DD-SN</code>).</p>
            <ul id="yedek-snapshotlar" class="liste"></ul>
            <p id="yedek-haric" class="yedek-haric"></p>
          </div>
        </div>
      </div>
    </section>
    <section id="gorunum-guncelleme" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Güncelleme</h1>
          <span class="rozet">Yedekli ve onaylı</span>
        </div>
      </div>
      <p class="aciklama">SeroBeyinn sistem dosyalarını GitHub resmi sürümünden (BeNKaYS/SeroBeyinn) veya yerel .zip paketinden doğrulanmış biçimde günceller. Kullanıcı notları, görevler, veritabanı ve ayarlar güncellenmez; hata olursa serobeyinn.py rollback ile geri alınabilir.</p>
      <div id="guncelleme-ozet" class="izgara"></div>
      <div class="kokpit-bolum">
        <h2>Güncelleme Denetimi</h2>
        <div class="arac-cubugu">
          <label>Kaynak
            <select id="guncelleme-kaynak">
              <option value="github">GitHub (Resmi Release · BeNKaYS/SeroBeyinn)</option>
              <option value="yerel">Yerel paket (.zip)</option>
            </select>
          </label>
          <label id="guncelleme-paket-alan" hidden>Paket yolu
            <input id="guncelleme-paket" type="text" maxlength="500" placeholder="/yol/serobeyinn-v3-X.Y.Z.zip">
          </label>
          <button id="guncelleme-kontrol" type="button">Kontrol Et</button>
          <button id="guncelleme-uygula" type="button" disabled>Güncelle</button>
        </div>
        <p id="guncelleme-sonuc" class="aciklama"></p>
      </div>
    </section>
    <section id="gorunum-yardim" class="gorunum" hidden>
      <div class="kokpit-ust">
        <div class="kokpit-ust-sol">
          <h1>Yardım ve Kullanım Rehberi</h1>
          <span class="rozet iyi">Kasa + Skill + Web</span>
        </div>
        <a href="#kokpit" class="dugme-bag">Kokpite dön</a>
      </div>
      <p class="aciklama">SeroBeyinn hafıza sisteminin çalışma mantığı, sohbet tetikleyicileri, tüm menüler, alt özellikler ve günlük kullanımda işini kolaylaştıracak püf noktaları.</p>

      <h2>1. SeroBeyinn Nasıl Çalışır?</h2>
      <div class="yardim-izgara">
        <div class="yardim-kart">
          <h3>Tek Kaynak: Yerel Markdown Kasa</h3>
          <p>Tüm notların, görevlerin ve AI hafızan bilgisayarındaki düz Markdown dosyalarında tutulur (Obsidian ile de açabilirsin). Bulut, abonelik veya harici hesap yoktur.</p>
          <ul>
            <li><strong>Eşitleme (<code>sync</code>):</strong> Dosyalar yerel SQLite dizinine indekslenir; AI ajanları ve bu web paneli o dizini okur.</li>
            <li><strong>Güvenli yazma:</strong> Web paneli doğrudan dosya ezmez; CLI komutları, kilitler ve sır süzgeci üzerinden yazar.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Skill ve Hook Mekanizması</h3>
          <p>Antigravity, Claude Code, Codex, OpenCode ve Kiro yeni sohbet açtığında hook dosyası üzerinden çekirdek hafızanı otomatik okur.</p>
          <ul>
            <li><strong>Açılışta:</strong> <code>Core.md</code>, <code>Kurallar.md</code>, <code>Last-Session.md</code> ve <code>Threads.md</code> bağlama girer.</li>
            <li><strong>Kapanışta:</strong> Biten işler ve dokunulan kaynaklar işlem kaydı (receipt) olarak izlenir.</li>
          </ul>
        </div>
      </div>

      <h2>2. Hafıza Nasıl Tetiklenir? (Sohbette Kullanacağın İfadeler)</h2>
      <table class="yardim-tablo">
        <thead>
          <tr><th>Sohbette Ne Dersin?</th><th>Ne Olur?</th><th>Etkilenen Dosya</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><code>merhaba</code> · <code>selam</code> · <code>nasılsın</code></td>
            <td>Açık projedeki görevleri sorumlusundan bağımsız hatırlatır; devam etmek için onayını bekler.</td>
            <td><code>tasks/*.md</code></td>
          </tr>
          <tr>
            <td><code>oturumu kasaya yaz</code></td>
            <td>Oturumda yapılanları, alınan kararları, yarım kalan işleri ve yeni öğrenimleri kalıcı hafızaya işler.</td>
            <td><code>Last-Session.md</code>, <code>Threads.md</code>, <code>Journal.md</code></td>
          </tr>
          <tr>
            <td><code>bunu Journal'a ekle</code> · <code>öğrendiklerimizi yaz</code></td>
            <td>Çalışırken ortaya çıkan teknik gözlem, tercih veya açık soruyu çalışma günlüğüne ekler.</td>
            <td><code>Journal.md</code></td>
          </tr>
          <tr>
            <td><code>bir daha ... yapma</code> · <code>önce sor</code></td>
            <td>Kişisel çalışma kuralını tarihli biçimde kalıcı kurallara yazar; sonraki tüm sohbetlerde uygulanır.</td>
            <td><code>Kurallar.md</code></td>
          </tr>
          <tr>
            <td><code>hatırla ...</code> · <code>kasada ara ...</code></td>
            <td>Önceki kararları, proje notlarını ve ilgili kayıtları dizinden bulup bağlama getirir.</td>
            <td>Tüm görünür dizin</td>
          </tr>
          <tr>
            <td><code>görev ekle ...</code> · <code>proje durumu</code></td>
            <td>Yeni görev açar veya projedeki aktif/engellenmiş görevlerle son durumu özetler.</td>
            <td><code>tasks/*.md</code></td>
          </tr>
        </tbody>
      </table>

      <h2>3. Menüler ve Alt Özellikler</h2>
      <div class="yardim-izgara">
        <div class="yardim-kart">
          <h3>Kokpit <a href="#kokpit">Aç</a></h3>
          <p>Sistemin genel kontrol ekranı. Özet kartlara tıklayarak ilgili bölüme tek tıkla geçebilirsin.</p>
          <ul>
            <li><strong>Üst çubuk:</strong> Kasada hızlı arama kutusu, <code>Yenile</code> ve bu <code>Yardım</code> düğmesi.</li>
            <li><strong>Özet kartları:</strong> Doktor sağlığı, açık görev sayısı, hafıza doluluğu, bekleyen/bayat öğeler.</li>
            <li><strong>Odak görevler:</strong> Hızlı görev ekleme satırı (Enter ile ekler) ve acil/aktif görev listesi.</li>
            <li><strong>Sağ sütun:</strong> Hafıza doluluk özeti ve son işlem kayıtları.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Görevler <a href="#gorevler">Aç</a></h3>
          <p><code>tasks/</code> klasöründeki görevleri 6 sütunlu Kanban panosunda yönetir.</p>
          <ul>
            <li><strong>Sütunlar:</strong> Gelen, Aktif, Bekliyor, Engellendi, Bitti, İptal.</li>
            <li><strong>Yeni görev formu:</strong> Başlık, Sorumlu (<code>ben</code>, <code>ajan</code>, <code>claude</code> vb.), Proje, Durum ve Açıklama.</li>
            <li><strong>Filtreler:</strong> Proje seçici, Sorumlu filtresi, metin araması ve <code>Kapalıları göster/gizle</code>.</li>
            <li><strong>Kart aksiyonları:</strong> Açılır listeden anında durum değiştirme ve kart detay önizleme.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Graf <a href="#graf">Aç</a></h3>
          <p>Kasandaki eşitlenmiş notları ve aralarındaki <code>[[wiki]]</code> / Markdown bağlantılarını iki yarımküreli beyin haritasında gösterir.</p>
          <ul>
            <li><strong>Mod: Beyin / Serbest:</strong> Beyin haritası ile serbest ağ görünümü arasında geçiş yapar.</li>
            <li><strong>Modül filtreleri:</strong> <code>Bilgi</code>, <code>Görevler</code>, <code>Günlük</code>, <code>Hafıza</code>, <code>Diğer</code> düğmelerine tıklayınca ilgili düğümler vurgulanır.</li>
            <li><strong>Etkileşim:</strong> Sürükleyerek gez, tekerlekle yakınlaştır, <code>Ortala</code> ile sıfırla; düğüme tıklayınca sağda Markdown önizleme açılır.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Gözden geçir <a href="#gozden-gecir">Aç</a></h3>
          <p>Unutulan veya biriken işleri yakalamak için salt okunur triage ekranı.</p>
          <ul>
            <li><strong>Gelen kutusu:</strong> <code>000-Inbox</code> klasör bazında öğe sayıları ve en eski not yaşı.</li>
            <li><strong>Bayat konular ve görevler:</strong> Uzun süredir hareket görmeyen başlıklar.</li>
            <li><strong>Taslak notlar:</strong> <code>taslak / draft / proposed</code> durumundaki notlar.</li>
            <li><strong>Sağ önizleme:</strong> Seçilen kaydı okunabilir Markdown formatında açar.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Arama <a href="#arama">Aç</a></h3>
          <p>AI ajanlarının kullandığı dizinde en az 2 harfle hızlı tam metin araması yapar.</p>
          <ul>
            <li><strong>Vurgulama:</strong> Eşleşen kelimeler sonuç özetinde öne çıkarılır.</li>
            <li><strong>Markdown okuyucu:</strong> Sonuca tıklayınca sağ panelde ham kod yerine başlık, tablo ve listeli temiz görünüm açılır.</li>
            <li><strong>Temizle:</strong> Aramayı ve önizlemeyi tek tıkla sıfırlar.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>İşlem Kayıtları (Receipts) <a href="#makbuzlar">Aç</a></h3>
          <p>Son 14 günde AI ajanlarının kasada hangi dosyalara dokunduğunu ve ne yaptığını denetleme ekranı.</p>
          <ul>
            <li><strong>Özet kartları:</strong> Toplam kayıt, dokunulan farklı dosya sayısı, son kayıt zamanı, saklanan gizli kaynak sayısı.</li>
            <li><strong>Gün gruplu akış:</strong> Bugün, Dün ve tarih başlıkları altında saat + özet + dosya yolu etiketleri.</li>
            <li><strong>Filtre:</strong> Özet metninde veya dosya yolunda anlık süzme.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Hafıza <a href="#hafiza">Aç</a></h3>
          <p>AI'ın oturumlar arası taşıdığı Companion dosyalarını inceleme ve bakım ekranı.</p>
          <ul>
            <li><strong>Sınır takipli dosyalar:</strong> <code>Last-Session.md</code> ve <code>Threads.md</code> için renkli doluluk çubukları (yeşil / sarı / kırmızı).</li>
            <li><strong>Çekirdek dosyalar:</strong> <code>Core.md</code>, <code>Kurallar.md</code> ve <code>Journal.md</code>; tıklayınca sağda okunabilir.</li>
            <li><strong>Sıkıştır:</strong> Limit dolduğunda eski girdileri silmeden arşive taşır (<code>companion-compact</code>).</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Sol Panel ve Başlık Araçları</h3>
          <p>Tüm sayfalarda sabit kalan kenar çubuğu kontrolleri.</p>
          <ul>
            <li><strong>Özel başlık:</strong> Sol üstteki başlığa çift tıkla veya <code>✎</code> ile kendi adını yaz (kalıcı kaydedilir).</li>
            <li><strong>Eşitle:</strong> Yeni/değişen notları dizine işler (<code>serobeyinn.py sync</code>).</li>
            <li><strong>Mod rozeti ve kapatma:</strong> <code>Yazma açık / Salt okunur</code> durumu, <code>Sunucuyu kapat</code> (boşta 30 dk sonra otomatik kapanır).</li>
          </ul>
        </div>
      </div>

      <h2>4. Püf Noktaları ve Güvenlik</h2>
      <div class="yardim-izgara">
        <div class="yardim-kart">
          <h3>Ajan Görev Akışı (@ajan)</h3>
          <ul>
            <li>Kendi yapacağın işlere <code>ben</code>, AI'a vereceğin işlere <code>ajan</code> (veya <code>claude</code>, <code>codex</code>, <code>antigravity</code>) yaz.</li>
            <li>Proje alanında kayıtlı çalışma alanı kimliğini kullan (ör. <code>SeroBeyinn</code>); klasör yolu yazma. Görevler sorumlusu kim olursa olsun hatırlatılır; onayın olmadan başlanmaz.</li>
            <li>Yeni görev veya not ekledikten sonra dışarıdan dosya değiştirdiysen mutlaka <strong>Eşitle</strong>'ye bas.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Gizlilik ve Güvenlik Kalkanı</h3>
          <ul>
            <li><strong>Özel notlar sızmaz:</strong> <code>visibility: private</code> notlar ve <code>Kasa / Şifre / Finans / Müşteri</code> klasörleri web arayüzüne ve ajan dizinine hiç girmez.</li>
            <li><strong>Parola kuralı:</strong> Şifreleri düz metin notlarda değil parola yöneticisinde tut.</li>
            <li><strong>Yalnız yerel ağ:</strong> Sunucu sadece <code>127.0.0.1</code> dinler; dış internete veya CDN'e tek istek gitmez.</li>
          </ul>
        </div>
        <div class="yardim-kart">
          <h3>Bakım, Çakışma ve Kısayol</h3>
          <ul>
            <li><strong>Sıkıştırma veri silmez:</strong> Eski oturum kayıtları arşive aynen taşınır, geri okunabilir.</li>
            <li><strong>Revizyon koruması:</strong> Aynı görev hem Obsidian hem Web'den değişirse çakışma uyarısı verir, veri ezilmez.</li>
            <li><strong>Salt okunur mod:</strong> Aynı bilgisayarda başka yerel sunucular çalışırken <code>serobeyinn.py web ac --read-only</code> ile açabilirsin.</li>
            <li><strong>Kısayol:</strong> Masaüstündeki <code>SeroBeyinn Web.command</code> güncel web kodunu kasaya otomatik aktarır ve sunucuyu temiz başlatır.</li>
          </ul>
        </div>
      </div>
    </section>
  </main>
</div>
<div id="bildirim" aria-live="polite"></div>
<dialog id="gelistirici-modal" class="gelistirici-modal" aria-labelledby="dev-baslik">
  <div class="dev-card">
    <div class="dev-ust">
      <div class="dev-noktalar">
        <span class="dev-nokta k" aria-hidden="true"></span>
        <span class="dev-nokta s" aria-hidden="true"></span>
        <span class="dev-nokta y" aria-hidden="true"></span>
        <span>~/BeNKaYS/profile.sh - bash</span>
      </div>
      <button id="gelistirici-kapat" type="button" class="dev-kapat" title="Kapat" aria-label="Kapat">×</button>
    </div>
    <div class="dev-govde">
      <div class="dev-komut"><span>root@benkays</span>:~$ ./whoami.sh</div>
      <div id="dev-baslik" class="dev-ad">SERCAN ÖZDEMİR</div>
      <div class="dev-mahlas">BeNKaYS</div>
      <div class="dev-unvan">Bilişim Teknolojileri Öğretmeni · Makine Öğrenmesi · C++</div>
      <hr class="dev-divider" data-label="// HAKKIMDA">
      <p class="dev-metin">Eğitim ve yazılımı birleştiren, özellikle <strong>C++</strong>, <strong>algoritmalar</strong> ve <strong>Makine Öğrenmesi</strong> üzerine projeler geliştiren bir yazılım öğretmeniyim.<br>Karmaşık sistemleri sade ve anlaşılır hale getirmek temel prensibimdir.</p>
      <hr class="dev-divider" data-label="// BECERİLER &amp; TEKNOLOJİ">
      <div class="dev-ikili">
        <div>
          <div class="dev-beceri"><div class="dev-beceri-ust"><span>Makine Öğrenmesi</span><span>80%</span></div><div class="dev-cubuk"><div class="dev-dolgu" data-pct="80"></div></div></div>
          <div class="dev-beceri"><div class="dev-beceri-ust"><span>C++ &amp; OOP</span><span>95%</span></div><div class="dev-cubuk"><div class="dev-dolgu" data-pct="95"></div></div></div>
          <div class="dev-beceri"><div class="dev-beceri-ust"><span>Algoritma Tasarımı</span><span>85%</span></div><div class="dev-cubuk"><div class="dev-dolgu" data-pct="85"></div></div></div>
          <div class="dev-beceri"><div class="dev-beceri-ust"><span>Eğitim Odaklı Dev</span><span>95%</span></div><div class="dev-cubuk"><div class="dev-dolgu" data-pct="95"></div></div></div>
          <div class="dev-beceri"><div class="dev-beceri-ust"><span>Python</span><span>70%</span></div><div class="dev-cubuk"><div class="dev-dolgu" data-pct="70"></div></div></div>
          <div class="dev-rozetler">
            <span class="dev-rozet">C++</span><span class="dev-rozet">Python</span><span class="dev-rozet">OpenCV</span>
            <span class="dev-rozet">Git</span><span class="dev-rozet">Linux</span><span class="dev-rozet">VSCode</span><span class="dev-rozet">ML</span>
          </div>
        </div>
        <div>
          <div class="dev-qr-alan">
            <div class="dev-qr-sekmeler">
              <button type="button" class="dev-qr-tab secili" data-qr="wa">WhatsApp</button>
              <button type="button" class="dev-qr-tab" data-qr="mail">E-posta</button>
            </div>
            <canvas id="dev-qr" width="116" height="116" aria-label="İletişim QR kodu"></canvas>
            <div id="dev-qr-etiket" class="dev-qr-etiket">WhatsApp QR</div>
          </div>
          <div class="dev-iletisim">
            <a class="dev-bag" href="mailto:sercanozdemir@yandex.com"><span>📧</span><span>sercanozdemir@yandex.com</span><small>--mail</small></a>
            <button type="button" class="dev-bag" data-kopyala="0506 885 85 85"><span>💬</span><span>WhatsApp · 0506 885 85 85</span><small>--chat</small></button>
            <button type="button" class="dev-bag" data-kopyala="github.com/BeNKaYS"><span>🐙</span><span>github.com/BeNKaYS</span><small>--github</small></button>
          </div>
        </div>
      </div>
      <div class="dev-alt">
        <span class="dev-alinti">Gündüz sınıf, gece terminal.</span>
        <span class="dev-sayac">[ BeNKaYS · yerel ]</span>
      </div>
    </div>
  </div>
</dialog>
</body>
</html>
"""

_UNLOCK = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SeroBeyinn Web: oturum</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="/app.css">
</head>
<body>
<div class="kilit"><div class="kart">
  <div class="marka"><span class="limon" aria-hidden="true">🧠</span><strong>SeroBeyinn Web</strong></div>
  <p>{message}</p>
  <form method="get" action="/">
    <input type="password" name="token" required autocomplete="off" aria-label="Oturum belirteci" placeholder="Oturum belirteci">
    <button type="submit">Aç</button>
  </form>
</div></div>
</body>
</html>
"""


def index_page(csrf, read_only):
    return _INDEX.format(csrf=html.escape(csrf, quote=True), read_only='1' if read_only else '0')


def unlock_page(failed):
    message = ('Belirteç geçersiz ya da bu sunucu yeniden başladı. ' if failed else '') + \
        'Oturum açmak için terminalde serobeyinn.py web ac çalıştır ya da yazdırdığı adresteki belirteci gir.'
    return _UNLOCK.format(message=html.escape(message))
