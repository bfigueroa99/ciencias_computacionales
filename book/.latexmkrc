# `latexmk -c` solo borra las extensiones que conoce: sin esto quedaban el índice de listados (main.lol)
# y el .aux que deja cada archivo con \include.
$clean_ext = 'lol';
push @std_small_cleanup_files, glob '*/*.aux';
