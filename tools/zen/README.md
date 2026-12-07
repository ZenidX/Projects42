# zenidx

Un espacio de trabajo para los packs de ejercicios de 42: eliges un pack una
vez y todos los paneles de Terminator se apuntan solos a él — árbol de
ficheros, norminette y tests, refrescándose mientras editas.

```
+---------------+-------------+---------------+
|               | watch tree  |               |
| zenpack       +-------------+ asistente     |
|   + shell     | norminette  |               |
|               +-------------+---------------+
|               | watch tests | shell del pack|
+---------------+-------------+---------------+
```

## Instalación

Vive dentro de [ZenidX/Projects42](https://github.com/ZenidX/Projects42), en
`tools/zen/`. Para instalarlo en otra máquina:

```sh
git clone https://github.com/ZenidX/Projects42.git ~/zenidx
cd ~/zenidx/tools/zen
./install.sh --dry-run             # mira qué haría
./install.sh
```

Si solo quieres el tooling y no los ejercicios, copia la carpeta `tools/zen/`
a donde sea y lanza el `install.sh` desde ahí: no depende de estar dentro del
repo.

Abre una terminal nueva y ya tienes `zen`, `zenlayout`, `zenpack`, `zentest`.

Es idempotente: relánzalo para actualizar. Todo lo que sobrescribe se guarda
antes con sufijo `.bak`. Si ya usas Terminator, **solo se sustituye la sección
`[layouts]`** de tu config; tu perfil, tus keybindings y tu `global_config` se
quedan como están.

### Dependencias

Imprescindibles: `terminator`, `watch` (procps), `awk`, `sed`.
Opcionales: `tree`, `norminette`, `flake8`, `cc`, `git` — sin ellos solo falla el panel
que los use.

```sh
sudo apt install terminator procps gawk tree
```

## Uso

```sh
zenhelp       qué se puede hacer aquí: el mapa completo
zen           menú de configuración del espacio
zenlayout     abre Terminator con el layout configurado
zenpack       elige o crea un pack (y te deja en su repo/)
zentest       lanza los tests del pack activo
zennorm       norminette (o flake8 si el repo es Python) con los flags del pack
zengit        git para los repos de entrega (vogsphere)
zenlibft      lleva tu libft maestra (lib/libft) a los proyectos y vuelta
zcd repo      salta al repo del pack activo
```

`zenhelp` sin argumentos lista todo por para-qué-sirve; `zenhelp zengit` enseña
la ayuda de ese comando y `zenhelp -a` las enseña todas seguidas. No duplica
nada: cada script lleva su ayuda en su cabecera y `zenhelp` va a buscarla.

El menú de `zen` agrupa lo que se toca a diario: el layout, los intervalos de
refresco de cada panel de vigilancia y el pack activo. Al aplicar, regenera la
sección `[layouts]` de Terminator y puede relanzarlo.

### Layouts

| Nombre    | Paneles | Para qué                                    |
|-----------|---------|---------------------------------------------|
| `default` | 6       | el completo, con panel de asistente          |
| `focus`   | 4       | sin asistente: pantallas pequeñas            |
| `tests`   | 1       | solo los tests, a pantalla completa          |
| `solo`    | 1       | una terminal suelta dentro del pack          |

`zenlayout -l focus` abre uno concreto sin cambiar la configuración.

## Cómo está montado

Scripts independientes que se comunican por **un fichero de estado**:

```
~/.local/state/zenidx/current-pack     <- lo escribe zenpack, lo leen todos
```

```
zenpack    elige el pack y lo escribe en el estado        (el único que escribe)
zenin      ejecuta un comando dentro del pack activo      (la primitiva)
zenwatch   envuelve zenin en `watch -n`                   (los paneles)
zentest    compila y lanza el runner de tests del pack
zenshell   shell interactiva dentro del pack
zenlayout  abre Terminator con el layout configurado
zennorm    norminette, o flake8 si en el repo solo hay .py; flags en .zennorm
zengit     git para los repos de entrega, con el .git fuera del árbol
zenlibft   copia lib/libft a <pack>/repo/libft y trae lo nuevo de vuelta
zen        menú de configuración; genera los layouts
zenhelp    el mapa de todo lo anterior; delega el detalle en cada -h
```

`zenlibft` existe porque la libft se reutiliza en casi todo el cursus, pero
vogsphere necesita los ficheros dentro de cada `repo/`: un enlace simbólico no se
entrega. La maestra vive en `~/zenidx/lib/libft` (ver su README) y `zenlibft` la
copia al `repo/libft` del pack activo; `zenlibft -b` hace el camino de vuelta con
lo que hayas añadido en el proyecto, y antes de tocar la maestra comprueba en un
temporal que cada `.c` nuevo compila, pasa norminette y está en `SRCS`. Solo pisa
un fichero si el destino no pierde nada (el Makefile se compara por palabras, así
que añadir un `.c` a una línea de `SRCS` no es un conflicto); si los dos lados han
cambiado enseña el diff y no lo toca sin `-f`. `zenlibft -l` dice qué packs van
al día.

`zengit` resuelve un problema concreto: el `.git` de cada repo de vogsphere no
vive dentro del pack, sino en `~/.local/share/zenidx-vogsphere/<slug>.git` con
`core.worktree` apuntando de vuelta. Así el repo de `~/zenidx` puede versionar
los ficheros de los ejercicios como ficheros normales en lugar de como un
gitlink vacío, y las entregas siguen funcionando igual. Te sitúas dentro del
pack y llamas a `zengit status`, `zengit push`, lo que sea. `zengit -l` lista
los repos gestionados.

Para dar de alta uno nuevo, crea el directorio y llama a `zengit init` desde el
pack. Registra `repo/` si existe, y el propio pack si no (hay packs de las dos
formas: `piscine/005_c03/repo`, pero `piscine/016_rush00` a pelo):

```bash
mkdir -p ~/zenidx/packs/cursus/M1/100_ft_printf/repo
cd ~/zenidx/packs/cursus/M1/100_ft_printf && zengit init
zengit remote add origin vogsphere@vogsphere.42<campus>.com:vogsphere/<id>
```

El árbol de trabajo es siempre el que quedó registrado en el alta, no el
directorio desde el que llamas: `zengit add .` desde `piscine/005_c03` añade lo
que hay bajo `repo/`, nunca el `subject.pdf` ni el `test/` del pack.

El slug sale de la ruta sin el directorio del milestone (`piscine/005_c03/repo`
→ `piscine-005_c03`, `cursus/M0/001_Libft/repo` → `cursus-001_Libft`), así que
**renombrar un pack deja su git-dir huérfano**: hay que renombrar también el
`.git` del store. Moverlo de sitio, aunque sea de un milestone a otro, solo
obliga a reapuntar el `core.worktree`:

```bash
cd ~/.local/share/zenidx-vogsphere
mv viejo.git nuevo.git
git --git-dir=nuevo.git config core.worktree ~/zenidx/packs/etapa/NNN_nombre/repo
```

Como cada panel resuelve el pack **en cada vuelta del watch**, cambiar de pack
con `zenpack` reapunta los seis sin reiniciar nada.

### Dónde queda cada cosa

```
~/.local/bin/zen*                       los scripts
~/.local/share/zenidx/layouts.conf.in   plantilla de layouts
~/.local/share/zenidx/test/Makefile     semilla para packs nuevos
~/.local/share/zenidx/zenidx.sh         PATH + funciones zcd y zenpack
~/.config/zenidx/config                 ajustes (los edita `zen`)
~/.config/terminator/config             solo la sección [layouts]
~/.local/state/zenidx/current-pack      pack activo
~/zenidx/packs/                         tus ejercicios
```

## Estructura de un pack

```
~/zenidx/packs/ETAPA/NNN_nombre/      (o ETAPA/MN/NNN_nombre)
├── repo/          el repo que entregas (ex00, ex01, ...)
├── test/          Makefile + test.c -> compila `runner`
├── subject.pdf
└── extra/
```

La **etapa** es el tramo de 42 (`piscine`, `cursus`, `outercore`) y el nombre va numerado
`NNN_`, de `000` a `999`, en el orden en que se hacen los proyectos — que no es
el alfabético y es el que quieres ver en el menú:

```
packs/piscine/000_shell00 ... 015_c13, 016_rush00 ... 019_bsq
packs/cursus/M0/000_C-piscine-reloaded, M0/001_Libft, M1/100_ft_printf ...
```

El número es solo una convención de nombre: `zenpack` lo entiende, pero un pack
sin numerar sigue funcionando. Para elegir no hace falta teclearlo entero —
valen el nombre exacto, el nombre sin prefijo y el número suelto, y si hay dos
candidatos se pide desempatar con la etapa delante:

```sh
zenpack 005_c03      zenpack c03      zenpack 005      zenpack cursus/000
```

### Milestones

Una etapa con muchos proyectos por delante se parte en **milestones**, uno por
directorio: `ETAPA/M0/`, `ETAPA/M1/`, … hasta `M9/`, con sus packs dentro. La
numeración sigue la centena del milestone (`M1/100_ft_printf`,
`M1/101_get_next_line`), así que el número sigue siendo único en la etapa y
`zenpack 101` lleva al mismo sitio que antes. Los títulos viven en
`ETAPA/.milestones`, una línea `N = título` por milestone:

```
# packs/cursus/.milestones
0 = rank 00 · arranque
1 = rank 01 · fundamentos
```

Con ese fichero, el menú pregunta **primero por el grupo y luego por el pack**,
en vez de soltar una lista de cincuenta proyectos numerados:

```
   0) piscine                                 20 packs
   1) cursus · rank 00 · arranque              2 packs
   2) cursus · rank 01 · fundamentos en C      4 packs <- actual
   …
   8) outercore  (9 milestones)                0 packs
```

Las opciones empiezan en 0 y las etapas van en el orden en que se hacen en 42
(piscine, cursus, outercore), no en el alfabético; en la piscine, además, la
opción coincide con el número del pack (`4` es `004_c02`). En cada pregunta,
también en las de crear un pack, `v` vuelve a las etapas y `q` sale sin tocar
nada.

Una etapa sin directorios `MN/` ni `.milestones` no se parte y se lista entera — que es lo que le va
a `piscine`. Y cuando solo hay un grupo, el primer paso se salta.

`zenpack -n` pregunta la etapa, el milestone si la etapa los usa, crea el pack
dentro de su `MN/` (y el `MN/` si aún no existe) y propone el siguiente número
libre de esa centena (`100`, `101`, …); si escribes tú un `NNN_`, manda el tuyo.

### El outer core

Después del common core viene el **outer core**: las especialidades. En
`packs/outercore/` los milestones no son rangos que se cierran uno tras otro,
sino las 9 ramas (*layers*) del holy graph de la intra:

```
# packs/outercore/.milestones
0 = Algo, IA y datos          5 = Gráficos y videojuegos
1 = Seguridad                 6 = Criptografía y matemáticas
2 = DevOps y redes            7 = Desarrollo
3 = Web y móvil               8 = Experiencia profesional
4 = Sistema y kernel
```

La etapa existe aunque aún no tenga packs: basta el `.milestones`. Mientras está
vacía, el menú de `zenpack` la enseña en una sola línea,
`outercore  (9 milestones)   0 packs`; al elegirla va directo a crear el primer
pack, pregunta la rama y numera desde su centena (`outercore/M4/400_malloc`).
Desde ese momento sale como cualquier otro grupo: `outercore · Sistema y kernel`. Un proyecto que esté en varias ramas (zappy está en
cuatro) va en la primera en la que aparece. Qué proyectos tiene cada rama, con
su duración y sus requisitos, está en `ref/outercore.md`.

`zentest` equivale a `cd <pack>/test && make && ./runner ../repo`. El `test.c`
es **propio de cada pack** (sus casos prueban esos ejercicios); el instalador
solo deja el `Makefile`, que sí es común. `zenpack -n` crea un pack nuevo y le
copia el Makefile del pack más reciente, o el de la plantilla si es tu primera
instalación.

## Desinstalar

```sh
./uninstall.sh          quita scripts, plantillas y ajustes
./uninstall.sh --all    además restaura el config de terminator del .bak
```

Nunca toca `~/zenidx/packs`: tus ejercicios se quedan donde están. La línea
`# zenidx` de tu `.zshenv`/`.bashrc` hay que quitarla a mano.

## Notas

- El `PATH` va en `~/.zshenv` y no en `~/.zshrc` a propósito: los paneles de
  Terminator arrancan la shell en modo no interactivo (`zsh -c`), que no lee
  `.zshrc`. Si el `PATH` viviera allí, los paneles no encontrarían `zenwatch`.
- `watch -n N` espera N segundos **entre pasadas**, no desde el inicio de una a
  la siguiente. Como cada pasada de `zentest` recompila el runner, el periodo
  real es N + lo que tarde la compilación. Bajar de 2 a 0.5 quita espera muerta,
  pero no da refrescos a 2 Hz.
- `norminette` arranca un Python en cada pasada y es el panel más caro. Si notas
  el portátil caliente, súbelo a 5s desde `zen`.
- `zcd` es una función de shell y no un script porque un `cd` en un proceso hijo
  no afectaría a tu shell. Por lo mismo, `zenpack` es también una función que
  envuelve al script `~/.local/bin/zenpack` para poder saltar a `<pack>/repo`
  al terminar; solo salta si el pack se llegó a elegir (compara la marca de
  tiempo del fichero de estado), así que salir del menú con `q` no te mueve.
