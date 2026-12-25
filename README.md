# Sylvain Rayé — Landing page de profil professionnel

Landing page statique, responsive et sans dépendance externe, présentant le parcours professionnel de Sylvain Rayé (CTO, Project Manager, eCommerce & PIM Implementation Specialist).

## Aperçu local

Aucun build n'est nécessaire. Depuis le dossier du projet :

```bash
python3 -m http.server 4173
```

Puis ouvrir <http://localhost:4173>.

Le site peut ensuite être hébergé tel quel sur n'importe quel hébergement statique (Netlify, Vercel, GitHub Pages, Cloudflare Pages, serveur web classique).

## Structure

```text
.
├── index.html          # Page complète (une seule page)
├── css/styles.css      # Styles, mise en page responsive, animations
├── js/main.js          # Navigation mobile, défilement, révélations, compteurs
├── assets/
│   ├── banner.jpg      # Image de bannière (photographie de datacenter)
│   └── favicon.svg     # Monogramme SR
├── fonts/              # Polices auto-hébergées (Familjen Grotesk, Manrope)
└── README.md
```

## Contenu et confidentialité

- Seule information personnelle présente : **le prénom et le nom** (Sylvain Rayé).
- Aucun e-mail, numéro de téléphone, lieu de résidence, adresse postale, nationalité, photo ou réseau social n'est affiché.
- Le lieu de travail des employeurs et les localisations d'écoles ont également été retirés.
- Le PDF du CV n'est pas lié à la page, car il contient des coordonnées personnelles.
- Le contenu professionnel (poste, expériences, réalisations, certifications, outils) est repris des CV fournis (versions EN du 18.12.2026).

## Personnalisation

- **Couleurs et typographies** : variables CSS en tête de `css/styles.css` (`:root`).
- **Image de bannière** : remplacer `assets/banner.jpg` (format paysage 16:9 recommandé, ~2400 px de large).
- **Textes** : directement dans `index.html`, section par section.
- **Affichage des animations** : toutes respectent `prefers-reduced-motion`.

## Crédit photo

La photographie de bannière provient d'Unsplash (photo `allume-macbook-pro-a-cote-dune-tasse-grise-Px3iBXV-4TU`, laptop et image de produit). Licence Unsplash : utilisation gratuite, y compris commerciale, sans attribution obligatoire.

## Accessibilité et performance

- HTML sémantique, lien d'évitement, contrastes soignés, focus clavier visible.
- Navigation mobile avec `aria-expanded`, `inert` et fermeture par `Échap`.
- Polices et image servies localement : aucune requête vers un domaine tiers.
- Aucun framework, aucune étape de build.
