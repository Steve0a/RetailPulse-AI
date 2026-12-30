import streamlit as st


def apply_theme():
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
.st-key-details{background:white;border:1px solid #dfe4e9;border-radius:8px;padding:0 22px;gap:0!important}
.rplead{padding:18px 0;font-size:16px;line-height:1.55;overflow-wrap:anywhere}
.rplead strong{font-weight:600;font-size:18px;letter-spacing:-.25px}
.rplead div{color:#465970;margin-top:3px}
.st-key-details details{border:none!important;border-radius:0!important;border-top:1px solid #e3e8ef!important}
.st-key-details details summary{padding:14px 0!important;color:#004cbd}
.st-key-details summary p{font-weight:500;font-size:15px}
.rpquote{overflow-wrap:anywhere}
.rpquote div{font-size:14px;color:#536172}
.rpquote span{font-size:19px;letter-spacing:2px;color:#1456ba}
.rpquote i{font-style:normal;color:#ccd6e1}
.stApp .rpquote blockquote{border:none;background:transparent;color:#182534;margin:12px 0 2px;padding:0;font-size:20px;font-weight:500;line-height:1.5}
.st-key-reviewsteps{justify-content:flex-end;gap:8px}
.st-key-reviewsteps button{border-radius:50%!important;width:40px;height:40px;padding:0;gap:0}
.st-key-reviewsteps button [data-testid="stMarkdownContainer"]{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
@media(max-width:640px){.st-key-details{padding:0 14px}.stApp .rpquote blockquote{font-size:17px}}

.stApp, .stApp p, .stApp input, .stApp button, .stApp [data-baseweb="select"], .stApp h1, .stApp h2 {
 font-family:"IBM Plex Sans",Arial,sans-serif;
}
.stApp{background:#f8f9fa;color:#182534}
[data-testid="stHeader"]{background:white}
[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"]{display:none}
.stMainBlockContainer{max-width:1230px;padding:4rem 24px 3rem}
.stApp h1{font-size:28px;letter-spacing:-.7px;font-weight:600;line-height:1.25;padding:0}
.stApp h2{font-size:19px;letter-spacing:-.3px;font-weight:600;padding:0}
.stApp p{font-size:15px;line-height:1.45}
.stApp [data-testid="stCaptionContainer"] p,.stApp label p{color:#536172!important;font-size:14px}
.rphead,.rplogo{display:flex;align-items:center;gap:9px}
.rphead{justify-content:space-between;margin-bottom:12px}
[data-testid="stExpandSidebarButton"],[data-testid="collapsedControl"]{display:none!important}
.st-key-chartbox{margin-top:12px}
.st-key-steps{justify-content:flex-end}
.st-key-chartpick [data-baseweb="select"]>div{font-weight:600;font-size:17px}
.st-key-route a[aria-current]{color:#004cbd}
.rplogo{color:#10335b;font-size:21px;letter-spacing:-.65px;font-weight:700}
.rplogo svg{background:#0053e2;padding:5px;border-radius:6px;width:32px;height:32px}
.rphead a,.stApp .rphead a:visited{color:#004cbd;font-weight:500;font-size:14px;text-decoration:none}
.st-key-route{background:white;border:1px solid #dfe4e9;border-radius:8px;padding:6px;justify-content:space-between;gap:4px}
.st-key-route a{padding:9px 11px;border-radius:5px}
.st-key-route a p{font-weight:500;font-size:14px}
.st-key-route a[aria-current="page"],.st-key-route a[aria-current="true"]{background:#eaf1ff;color:#004cbd}
.st-key-route a:hover,.stApp button[kind="secondary"]:hover{color:#004cbd;background:#edf4ff;border-color:#bdd2ed}
.stApp button[kind="secondary"],.stApp [data-baseweb="select"]>div{background:#fff;border:1px solid #cdd4dc;border-radius:6px}
.stApp button[kind="secondary"]{min-height:40px}
.stApp [data-testid="stVerticalBlockBorderWrapper"],.stApp [data-testid="stVerticalBlock"][style*="1px solid"]{border-color:#dfe4e9}
.st-key-chartbox,.st-key-notes,.st-key-source,.st-key-summary,.st-key-signals{background:white;border:1px solid #dfe4e9;border-radius:8px;padding:22px}
.rpmetrics{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));background:white;border:1px solid #dfe4e9;border-radius:8px;padding:16px 0}
.rpmetrics div{padding:0 20px;border-left:1px solid #dfe4e9}
.rpmetrics div:first-child{border:none}
.rpmetrics span{display:block;color:#536172;font-size:14px;font-weight:500}
.rpmetrics b{font-size:27px;font-weight:600;letter-spacing:-.65px}
.rpmetrics small{margin-left:6px;color:#536172;font-size:13px}
.st-key-chartpick{flex:1;min-width:0}
.st-key-steps{gap:6px}
.st-key-steps button [data-testid="stMarkdownContainer"]{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
 .st-key-chartpick [role="combobox"]{font-weight:600}
.st-key-signals{margin-top:14px}
.st-key-steps button{gap:0;border-radius:50%!important;width:40px;padding:0}
.st-key-slices{gap:12px}
.st-key-slices [data-testid="stSelectbox"]{min-width:0}
@media(max-width:850px){
 .rpmetrics small{display:none}.rpmetrics div{padding:0 12px}
 .st-key-route{justify-content:flex-start}
}
@media(max-width:640px){
 .stMainBlockContainer{padding:3.8rem 14px 2rem}
 .stApp h1{font-size:24px}
 .st-key-chartbox,.st-key-notes,.st-key-source,.st-key-summary,.st-key-signals{padding:14px}
 .rpmetrics{grid-template-columns:repeat(6,1fr);row-gap:14px}
 .rpmetrics div{grid-column:span 2}.rpmetrics div:nth-child(-n+2){grid-column:span 3}
 .rpmetrics div:nth-child(3){border:0}.rpmetrics b{font-size:22px}
 .rpmetrics span{font-size:13px}
 .st-key-route{display:grid!important;grid-template-columns:1fr 1fr 1.45fr .83fr;gap:1px}
 .st-key-route a div:has(> [data-testid="stIconMaterial"]){display:none!important}
 .st-key-route a{width:100%!important;gap:0!important}
 .st-key-route a [data-testid="stMarkdownContainer"]{overflow:visible}
 .st-key-chartpick{min-width:100%!important}
 .st-key-chartbox [data-testid="stHorizontalBlock"]:has(.st-key-chartpick){display:grid!important;grid-template-columns:minmax(0,1fr);align-items:center;gap:8px}
 .st-key-route a *{min-width:0!important}
 .st-key-route a [data-testid="stMarkdownContainer"] p{font-size:12px!important}
 .st-key-route a [data-testid="stIconMaterial"]{display:none!important}
 .st-key-route a>div{gap:0!important}
 
 .st-key-steps{margin-left:auto}
 
 .st-key-route a{padding:9px 1px;justify-content:center}
 .st-key-route a [data-testid="stMarkdownContainer"]{margin:0}
 .st-key-route a span[data-testid="stIconMaterial"]{display:none}
 .st-key-steps{justify-content:flex-start}
 .st-key-route [data-testid="stElementContainer"]{width:auto!important;min-width:0!important}
 .st-key-route a p{white-space:nowrap}
 @media(max-width:380px){.st-key-route{grid-template-columns:repeat(2,1fr)}}
 .st-key-route a p{font-size:13px}
 .st-key-route [data-testid="stIconMaterial"]{display:none}
}
@media(prefers-reduced-motion:no-preference){
 .st-key-route a,.stApp button{transition:background-color .15s,color .15s}
 .st-key-chartbox .js-plotly-plot{animation:reveal .18s ease-out}
 @keyframes reveal{from{opacity:.65;transform:translateY(3px)}}
}
.rpdept{display:grid;grid-template-columns:20px minmax(125px,25%) 1fr 42px;align-items:center;gap:8px;min-height:32px;font-size:14px}
.rpdept img{grid-column:1;width:18px;height:18px;color:#1456ba}
.rpdept b{grid-column:4;text-align:right;font-weight:600}
.rpdept:hover,.rpdept:focus-visible{background:#f3f7fd}
.rpdept>span{grid-column:2}.rprail{grid-column:3;display:flex;overflow:hidden;background:#f1f4f8;border-radius:3px;height:18px}
.rprail i{display:block;text-align:center;line-height:18px;color:white;font-size:12px;font-style:normal;overflow:hidden}
.rplegend{display:flex;gap:14px;color:#485969;font-size:13px;margin-bottom:6px}
.rplegend i{display:inline-block;width:9px;height:9px;margin-right:5px;border-radius:2px}
.st-key-visible_comments{padding:10px 0;gap:9px}
.st-key-reviewsteps [data-testid="stCaptionContainer"]{white-space:nowrap}
@media(min-width:960px){
 .stMainBlockContainer{padding-top:3.85rem;padding-bottom:1rem;max-width:1340px}
 .stMainBlockContainer [data-testid="stVerticalBlock"]{gap:10px}
 .st-key-slices{margin-top:11px}
 .st-key-reportbody{margin-top:9px}
 .rphead{padding-bottom:6px}
 .st-key-finding .rplead{padding:0 4px;font-size:14px;border:none}
 .st-key-finding .rplead strong{font-size:15px;margin-right:10px}
 .st-key-finding .rplead div{display:inline}
 .rpdept{min-height:30px}
 .stMainBlockContainer .st-key-chartbox{margin:0;padding:14px 17px;gap:8px}
 .st-key-details{padding:0 17px}
 .rphead{margin-bottom:5px}
 .st-key-route{padding:3px 6px}
 .st-key-route a{padding:6px 8px}
 .stApp h1{font-size:24px}
 .rpmetrics{padding:9px 0}
 .rpmetrics b{font-size:24px}
 .rplead{padding:13px 0;border-bottom:1px solid #e3e8ef;font-size:15px}
 .rplead strong{font-size:17px}
 .stApp .rpquote blockquote{font-size:17px;line-height:1.4;margin:7px 0}
 .st-key-visible_comments{gap:6px}
 .st-key-reviewsteps button{height:36px;min-height:36px!important;width:36px}
 .st-key-details details summary{padding:9px 0!important}
}
@media(max-width:959px){
 .st-key-reportbody [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]){flex-wrap:wrap}
 .st-key-reportbody [data-testid="stColumn"]{width:100%!important;flex:1 1 100%!important}
}
@media(max-width:520px){
 .rpdept{grid-template-columns:16px 105px 1fr 30px;gap:6px;min-height:40px;font-size:13px}
}
@media(min-width:960px) and (max-height:730px){
 .stMainBlockContainer [data-testid="stVerticalBlock"]{gap:7px}
 .st-key-slices{margin-top:14px}
 .st-key-reportbody{margin-top:8px}
 .rpmetrics{padding:5px 0}
 .rpmetrics b{line-height:1.1;font-size:22px}
 .stMainBlockContainer .st-key-chartbox{padding:10px 15px;gap:5px}
 .rpdept{min-height:27px}
 .rplead{padding:8px 0}
 .st-key-visible_comments{padding:6px 0}
 .stApp .rpquote blockquote{font-size:16px}
 .rplogo svg{width:26px;height:26px}
 .st-key-route a{padding:5px 6px}
}
.rpshare{display:flex;align-items:center;justify-content:center;gap:clamp(18px,5vw,74px);padding:9px 0}
.rpring{width:clamp(132px,23vw,210px);aspect-ratio:1;display:grid;place-items:center;border-radius:50%}
.rpring>div{width:69%;height:69%;border-radius:50%;background:white;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:14px;color:#536172}
.rpring strong{font-weight:600;font-size:clamp(22px,3vw,34px);line-height:1.15;color:#182534}
.rpsharekey>div{display:grid;grid-template-columns:12px 86px 52px auto;align-items:center;gap:10px;padding:10px 0;font-size:16px}
.rpsharekey i{height:12px;border-radius:3px}
.rpsharekey b{text-align:right;font-weight:600}
.rpsharekey small{color:#536172}
.rpdots{position:relative;height:3px;background:#d9e1ec;border-radius:2px;margin:0 7px;grid-column:3}
.rpdots i{position:absolute;top:50%;width:13px;height:13px;transform:translate(-50%,-50%);border-radius:50%;background:#2464ca;box-shadow:0 0 0 2px white}
.rpdept:hover .rpdots i,.rpdept:focus-visible .rpdots i{background:#003785}
.rpscale{color:#536172;font-size:12px;min-height:22px}
.rpscale div{display:flex;justify-content:space-between;margin:0 4px}
@media(max-width:570px){
 .rpsharekey>div{grid-template-columns:10px 1fr auto;gap:6px;font-size:13px;padding:6px 0}
 .rpsharekey small{grid-column:2/-1;font-size:12px}
 .rpsharekey i{height:10px}
 .rpring{width:min(36vw,148px)}
 .rpscale{min-height:22px}
}
.topicmap{display:grid;gap:4px;max-width:1020px;margin:0 auto}
.topicrow{display:grid;grid-template-columns:1.45fr repeat(3,1fr) .42fr;align-items:center;gap:9px;text-align:center;font-size:14px;font-variant-numeric:tabular-nums}
.topicrow>span:first-child{text-align:left;line-height:1.2}
.topichead{color:#42556d;font-weight:500;padding-bottom:3px}
.topiccell{border-radius:4px;line-height:26px;font-weight:600;color:#1b3148}
.topicrow b{font-weight:600}
.topicrow:not(.topichead):hover{background:#f5f8fc}
@media(max-width:600px){
 .topicrow{font-size:12px;gap:3px;grid-template-columns:minmax(74px,1.6fr) repeat(3,1fr) .59fr}
 .topiccell{line-height:32px}
 .topichead{font-size:11px}
}
</style>""",
        unsafe_allow_html=True,
    )
