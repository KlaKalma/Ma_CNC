"""Vue coloree en un seul fichier HTML, a ouvrir d'un double-clic."""
s=open("vue/index.html").read(); d=open("vue/carte.json").read().replace("</","<\\/")
a=s.index("fetch('carte.json')"); b=s.index("then(s=>{",a); s=s[:a]+"Promise.resolve(JSON.parse(document.getElementById('donnees').textContent))."+s[b:]
i=s.index("<script>\n{"); open("out/pendant_cnc_pcb/carte_couleurs.html","w").write(s[:i]+'<script type="application/json" id="donnees">'+d+"</script>\n"+s[i:])
