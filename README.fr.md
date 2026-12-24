# MP3 Manager

[English](README.md) | **Français**

Un outil en ligne de commande pour Windows qui gère une bibliothèque MP3 personnelle : renommer les nouveaux téléchargements, les classer avec des préfixes, modifier leurs tags, choisir des morceaux dans des albums et tout copier sur une clé USB.

```text
Que voulez-vous faire ?

1. Nouveaux fichiers
2. Nouveaux fichiers (mode playlist)
3. Copier vers All et Current
4. Copier vers la clé USB
5. Modifier les métadonnées
6. Ajouter des morceaux depuis Albums
7. Corriger les pochettes
8. Retour
```

## Sommaire

- [Prérequis](#prérequis)
- [Installation](#installation)
- [Fonctionnement](#fonctionnement)
- [Guide du menu](#guide-du-menu)
- [Configuration](#configuration)
- [Limites connues](#limites-connues)
- [Structure du projet](#structure-du-projet)
- [Licence](#licence)

## Prérequis

- **Windows** (les menus utilisent `msvcrt`, qui n'existe que sous Windows)
- **Python 3.12** ou plus récent
- **[ffmpeg](https://ffmpeg.org/)** accessible dans le `PATH`, uniquement pour « Corriger les pochettes »
- Les paquets Python de `requirements.txt` :
  - `mutagen` lit et écrit les tags des MP3
  - `pyperclip` copie la valeur actuelle dans le presse-papiers quand vous la modifiez

## Installation

1. Téléchargez le projet et installez les paquets :

   ```bash
   git clone https://github.com/zakaria-khaldi/mp3-manager.git
   cd mp3-manager
   pip install -r requirements.txt
   ```

2. Facultatif : installez ffmpeg.

   ```bash
   winget install Gyan.FFmpeg
   ```

3. Lancez le script de configuration (ses messages sont en anglais) :

   ```bash
   python first_run.py
   ```

   Il ouvre une fenêtre pour choisir votre dossier de musique, demande le chemin de votre clé USB, crée les dossiers et écrit `config.json`. Si vous fermez la fenêtre sans rien choisir, il utilise `Music\MP3 Manager` dans votre dossier utilisateur.

4. Lancez le programme, en français ou en anglais :

   ```bash
   python mp3_manager_fr.py
   python mp3_manager.py
   ```

## Fonctionnement

### Dossiers

| Dossier | Contenu |
| --- | --- |
| `Temp` | Les nouveaux téléchargements, à renommer |
| `All` | Tous les morceaux que vous gardez |
| `Current` | Les morceaux que vous voulez sur votre clé USB |
| `Albums` | Les albums complets, un sous-dossier par album |

### Utilisation habituelle

1. Mettez vos nouveaux fichiers MP3 dans `Temp`.
2. Utilisez **Nouveaux fichiers** pour les renommer et leur ajouter un préfixe.
3. Utilisez **Copier vers All et Current** pour les ajouter à votre bibliothèque.
4. Branchez votre clé USB et utilisez **Copier vers la clé USB**.

### Préfixes

Un préfixe est un code court placé au début du nom de fichier. Il regroupe les morceaux d'une même catégorie quand les fichiers sont triés par nom.

| Type | Format | Exemple |
| --- | --- | --- |
| Catégorie | `<préfixe>-<nom>` | `F-Take On Me - a-ha.mp3` |
| Concert live | `L-<artiste> - <ville> <année>` | `L-Daft Punk - Paris 2007.mp3` |
| Album | `X-<initiales artiste>-<initiales album>-<piste>-<titre> - <artiste>` | `X-PF-TDSOTM-4-Time - Pink Floyd.mp3` |

Vous choisissez les préfixes de catégorie. La liste de `config.json` est un aide-mémoire, affiché quand vous traitez les morceaux un par un.

## Guide du menu

La plupart des menus réagissent à une seule touche, sans Entrée. Les numéros de morceau et d'album, ainsi que les textes à saisir, se valident avec Entrée.

### 1. Nouveaux fichiers

Traite les morceaux placés directement dans `Temp` :

1. Les renomme tous en `titre - artiste` d'après leurs tags, si vous le souhaitez.
2. Ajoute un préfixe, le même pour tous ou un par un.

Laisser le préfixe vide supprime celui qui existe (1 à 3 caractères suivis de `-`).

### 2. Nouveaux fichiers (mode playlist)

Pour les playlists téléchargées sous forme de dossiers. Mettez un dossier par playlist dans `Temp`, **sans fichier isolé à côté**. Le nom du dossier devient le préfixe de ses morceaux :

```text
Temp\F\Take On Me.mp3   ->   Temp\F-Take On Me.mp3
```

Ce mode retire aussi le texte `SpotiDownloader.com - ` des noms de fichiers, ainsi que tout préfixe existant de 1 ou 2 caractères. Il peut également renommer les morceaux en `titre - artiste`. L'aperçu montre un exemple, puis le renommage démarre tout seul après 4 secondes.

### 3. Copier vers All et Current

Copie les morceaux de `Temp` vers `All` et `Current`, puis propose de les supprimer de `Temp`. Un fichier du même nom dans le dossier de destination est remplacé.

### 4. Copier vers la clé USB

Copie les morceaux de `Current` vers la clé USB, en ignorant les noms de fichiers déjà présents. Rien n'est supprimé de la clé.

### 5. Modifier les métadonnées

Choisissez `All`, `Current` ou `Temp`, puis une page, puis un morceau. Vous pouvez :

- modifier son titre, son artiste, son album ou son numéro de piste
- ajouter ou supprimer un préfixe
- renommer le fichier librement, ou en `titre - artiste`
- en faire un concert live : entrez l'artiste, la ville et l'année, et les tags et le nom du fichier sont remplis

Quand vous modifiez un tag ou renommez un fichier librement, la valeur actuelle est copiée dans le presse-papiers pour que vous puissiez la coller et la corriger.

Les morceaux sont affichés 30 par 30 :

| Touche | Action |
| --- | --- |
| `a` | Page précédente |
| `e` | Page suivante |
| `z` | Choisir cette page, puis un numéro |
| `r` | Quitter |

### 6. Ajouter des morceaux depuis Albums

Choisissez une page, puis un album, puis tapez les numéros de piste voulus, séparés par des espaces (par exemple `3 7 10 12`). Les morceaux sont copiés dans `Current` avec un préfixe d'album. Les fichiers d'origine dans `Albums` ne sont pas modifiés.

### 7. Corriger les pochettes

Extrait la pochette de chaque morceau du dossier choisi et l'intègre à nouveau comme pochette avant standard, avec des tags ID3v2.3. Cela peut aider avec les lecteurs qui n'affichent pas certaines pochettes. L'audio n'est pas réencodé, et les morceaux sans pochette sont ignorés.

## Configuration

`first_run.py` crée `config.json`. Vous pouvez aussi copier `config.example.json` en `config.json` et le remplir vous-même :

```json
{
  "all_dir": "C:/Users/vous/Music/MP3 Manager/All",
  "current_dir": "C:/Users/vous/Music/MP3 Manager/Current",
  "temp_dir": "C:/Users/vous/Music/MP3 Manager/Temp",
  "usb_dir": "E:/",
  "albums_dir": "C:/Users/vous/Music/MP3 Manager/Albums",
  "prefixes": [
    "F: Années 80 et 90",
    "L: Concert live",
    "X: Album"
  ]
}
```

| Clé | Signification |
| --- | --- |
| `all_dir`, `current_dir`, `temp_dir`, `albums_dir` | Chemins des quatre dossiers |
| `usb_dir` | Chemin de la clé USB |
| `prefixes` | Aide-mémoire affiché au moment de choisir un préfixe |

Utilisez `/` dans les chemins, ou doublez chaque antislash (`\\`). Les deux versions du programme partagent ce fichier, et Git l'ignore.

Si vous relancez `first_run.py`, il demande une confirmation, garde vos préfixes et remplace les chemins des dossiers. Il ne déplace pas votre musique.

## Limites connues

- **Une saisie invalide peut fermer le programme**, par exemple une lettre à la place d'un nombre, ou un numéro absent de la liste.
- **Renommer un fichier avec un nom déjà utilisé** arrête le programme. Le fichier existant n'est pas écrasé.
- **Modifier un tag supprime la date du morceau.** C'est aussi le cas avec l'option concert live.
- **Supprimer un préfixe qui n'existe pas** arrête le programme.
- **Le mode playlist** s'arrête si `Temp` est vide ou contient des fichiers isolés.
- **Les albums** ne doivent contenir que des fichiers MP3, chacun avec son propre numéro de piste. Un numéro manquant arrête le programme, et un seul des morceaux qui partagent le même numéro est affiché.
- **Ne gardez que des MP3 avec des tags dans vos dossiers.** Les autres fichiers, ou les morceaux sans tags, peuvent arrêter le programme.

Si le programme s'arrête, vos fichiers restent où ils sont, mais une action sur plusieurs morceaux peut n'être faite qu'en partie. Relancez-le pour continuer.

## Structure du projet

| Fichier | Rôle |
| --- | --- |
| `mp3_manager.py` | Le programme, en anglais |
| `mp3_manager_fr.py` | Le même programme, en français |
| `first_run.py` | Première configuration : dossiers et `config.json` |
| `config.example.json` | Modèle de configuration |
| `requirements.txt` | Paquets Python à installer |

Le code de `mp3_manager_fr.py` comporte trois parties :

- **Des fonctions utilitaires** effacent l'écran, lisent les saisies et affichent les listes page par page.
- **`Song`** représente un fichier MP3 : ses tags, son renommage, ses préfixes, sa copie et sa pochette.
- **`MusicEditor`** charge la configuration et gère les menus.

Pour ajouter une entrée au menu principal, écrivez une méthode dans `MusicEditor` et ajoutez-la à `self.actions`. Le menu ne lit qu'une seule touche : il peut donc contenir au maximum 8 actions, plus « Retour ».

Pour retirer le texte d'un autre site de téléchargement, ajoutez-le à la liste `WATERMARKS` en haut du fichier.

## Licence

[MIT](LICENSE)
