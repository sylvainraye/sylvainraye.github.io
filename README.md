# Sylvain Rayé — Landing page de profil professionnel

Landing page statique en trois langues, responsive et sans dépendance externe, présentant le parcours professionnel de Sylvain Rayé (CTO, Project Manager, eCommerce & PIM Implementation Specialist).

## Langues

| Langue | Adresse | Textes |
|---|---|---|
| Anglais (par défaut) | `/` | `_data/i18n/en.yml` |
| Allemand (orthographe suisse) | `/de/` | `_data/i18n/de.yml` |
| Français | `/fr/` | `_data/i18n/fr.yml` |

À l'arrivée sur `/`, le visiteur est dirigé vers la langue de son navigateur, ou vers l'allemand si elle n'est pas disponible (`fallback_lang` dans `_config.yml`). Son choix dans le sélecteur de langue est mémorisé et reste prioritaire. `/de/` et `/fr/` ne redirigent jamais.

Les trois pages partagent le même gabarit, `_layouts/profile.html`. Pour changer un texte, modifier la même clé dans les trois fichiers. Les noms propres et les technologies, identiques partout, sont directement dans le gabarit.

## Aperçu local

Le site est construit avec [Jekyll](https://jekyllrb.com/), sans plugin. GitHub Pages le construit automatiquement à chaque push sur `main`.

```bash
make serve
```

Puis ouvrir <http://localhost:4000>. `make` liste toutes les commandes disponibles. Ouvrir `index.html` directement ne fonctionne plus.

## Tests

```bash
make test
```

Vérifie les traductions, les balises SEO, les données structurées, le sitemap et l'existence des fichiers liés.

## SEO

- `_includes/seo.html` : titre, description, adresse canonique, `hreflang`, Open Graph et données structurées (schema.org).
- `sitemap.xml` et `robots.txt` sont générés.
- Titres et descriptions : section `seo` des fichiers de langue.
- En cas de nouveau nom de domaine : changer `url` dans `_config.yml` et `BASE` dans `tests/test_site.py`.

## Structure

```text
.
├── _config.yml         # Configuration Jekyll
├── _data/              # Langues et textes traduits
├── _includes/seo.html  # Balises SEO
├── _layouts/           # Gabarit de la page
├── index.html, de/, fr/  # Une page par langue (en-tête seulement)
├── css/styles.css      # Styles, mise en page responsive, animations
├── js/main.js          # Navigation mobile, défilement, révélations, compteurs
├── assets/             # Images, favicon, image de partage (og-image.jpg)
├── fonts/              # Polices auto-hébergées (Familjen Grotesk, Manrope)
├── tests/              # Tests du site construit
├── makefile            # Commandes courantes (aperçu, tests, WebP…)
└── README.md
```

## Contenu et confidentialité

- Seule information personnelle présente : **le prénom et le nom** (Sylvain Rayé).
- Une photo et les liens LinkedIn et GitHub sont affichés. Aucun e-mail, numéro de téléphone, lieu de résidence, adresse postale ou nationalité n'est affiché.
- Le lieu de travail des employeurs et les localisations d'écoles ont également été retirés.
- Le PDF du CV n'est pas lié à la page, car il contient des coordonnées personnelles.
- Le contenu professionnel (poste, expériences, réalisations, certifications, outils) est repris des CV fournis (versions EN du 18.12.2026).

## Personnalisation

- **Couleurs et typographies** : variables CSS en tête de `css/styles.css` (`:root`).
- **Image de bannière** : remplacer `assets/banner.webp` (format paysage 16:9 recommandé, ~2400 px de large).
- **Textes** : dans `_data/i18n/`, une clé par texte.
- **Affichage des animations** : toutes respectent `prefers-reduced-motion`.

## Crédit photo

La photographie de bannière provient d'Unsplash (photo `allume-macbook-pro-a-cote-dune-tasse-grise-Px3iBXV-4TU`, laptop et image de produit). Licence Unsplash : utilisation gratuite, y compris commerciale, sans attribution obligatoire.

## Accessibilité et performance

- HTML sémantique, lien d'évitement, contrastes soignés, focus clavier visible.
- Navigation mobile avec `aria-expanded`, `inert` et fermeture par `Échap`.
- Polices et image servies localement : aucune requête vers un domaine tiers.
- Aucun framework JavaScript.
