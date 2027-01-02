# Le service demo-crashloop

## La situation

Depuis le déploiement de cette nuit, le service `demo-crashloop` redémarre en
boucle. Le programme est volontairement simple : il lit sa configuration,
puis reste en marche sans rien faire d'autre. Aucun changement de code n'a
été livré.

Trouvez pourquoi il s'arrête, corrigez la cause, et faites en sorte qu'il
tourne aussi après un redémarrage de la machine.

## Ce qui est demandé

### Mission

Ouvrez une session sur la machine du lab, comme dans le cours :

```bash
dsoxlab ssh alma-rhcsa-1
```

Sur Ubuntu (`--target ubuntu`), la machine s'appelle `ubuntu-lfcs-1`.
Diagnostiquez et corrigez directement sur la machine : il n'y a pas de script
à écrire.

### Objectif (état attendu)

- `demo-crashloop` est actif, et stable : il ne redémarre plus en boucle.
- Il démarre avec la machine.
- Son fichier de configuration appartient à root, et seul root peut le
  modifier.

### Contraintes

- Ne modifiez ni le programme ni son unité systemd : la panne n'est pas là.
- Ne désactivez pas SELinux ni le pare-feu pour faire taire un problème.

## Valider

Depuis votre poste, pas depuis la machine du lab :

```bash
dsoxlab check l3-service-diagnose
```

Sur Ubuntu, ajoutez `--target ubuntu`. Six tests regardent la machine :

| Test | Ce qu'il vérifie |
|---|---|
| fichier présent | le fichier de configuration attendu par le programme existe |
| propriétaire et droits | il appartient à root, sans droit d'écriture pour le groupe ni les autres |
| contenu | il contient le réglage que le programme exige |
| actif | le service est actif |
| stable | son état détaillé (`SubState`) est `running`, pas `auto-restart` ni `failed` |
| au démarrage | `systemctl is-enabled` répond `enabled` |

## Recommencer

```bash
dsoxlab reset l3-service-diagnose
```

La machine repart de la panne du début.
