#!/usr/bin/env bash

# USAGE:  dev/dist.sh ttytigers
#     or  dev/dist.sh pdfmanual
#     or  dev/dist.sh tag VERSION [OTHER OPTIONS FOR `git tag`]
#     or  dev/dist.sh beigepdf
#     or  dev/dist.sh remaster


ttytigers()
{
    defaultinparams="--left - --right - --top - --bottom -"
    defaultoutparams="--colourful y --left - --right - --top - --bottom - --balloon n --fullcolour y"
    for x in '' 'extra'; do
	mkdir -p "${x}ttytigers"
	for tiger in $(find "${x}tigers/" | grep -v '/\.' | grep '\.tiger$' | sed -e "s_^${x}tigers/__"); do
	    echo "building ${x}ttytiger: $tiger"
	    if [ ! -L "${x}tigers/$tiger" ]; then
		tigertool --import tigersay --file "${x}tigers/$tiger" $defaultinparams \
		         --export tigersay --platform linux --file "${x}ttytigers/$tiger" $defaultoutparams
		git add "${x}ttytigers/$tiger"
	    else
		ln -sf "$(readlink "${x}tigers/$tiger")" "${x}ttytigers/$tiger"
		git add "${x}ttytigers/$tiger"
	    fi
	done
    done
}


remaster()
{
    inparams="--left - --right - --top - --bottom -"
    xtermoutparams="--left - --right - --top - --bottom - --balloon n"
    linuxoutparams="--colourful y --left - --right - --top - --bottom - --balloon n --fullcolour y"
    for x in '' 'extra'; do
	mkdir -p "${x}ttytigers"
	for tiger in $(find "${x}tigers/" | grep -v '/\.' | grep '\.tiger$' | sed -e "s_^${x}tigers/__"); do
	    echo "remastering ${x}tiger: $tiger"
	    if [ ! -L "${x}tigers/$tiger" ]; then
		tigertool --import tigersay --file "${x}tigers/$tiger" $inparams \
		         --export tigersay --file "${x}tigers/$tiger" $xtermoutparams \
		         --export tigersay --platform linux --file "${x}ttytigers/$tiger" $linuxoutparams
		git add "${x}tigers/$tiger" "${x}ttytigers/$tiger"
	    else
		ln -sf "$(readlink "${x}tigers/$tiger")" "${x}ttytigers/$tiger"
		git add "${x}ttytigers/$tiger"
	    fi
	done
    done
}


pdfmanual()
{
    texi2pdf "manuals/tigersay.texinfo"
    for ext in `echo aux cp cps fn ky log pg toc tp vr op ops pgs vrs bak`; do
	if [ -f "tigersay.$ext" ]; then
	    unlink "tigersay.$ext"
	fi
    done
    if [ -d "tigersay.t2d" ]; then
	rm -r "tigersay.t2d";
    fi
    git add "manuals/tigersay.texinfo" "tigersay.pdf"
}


beigepdf()
{
    pdfjam --pagecolor 249,246,240 -o "tigersay+beige.pdf" "tigersay.pdf"
}


pdf()
{
    pdfmanual "$@"
}


tag()
{
    echo 'Testing executability'
    ./src/__main__.py -l >/dev/null || exit 1
    ./src/__main__.py -L >/dev/null || exit 1
    ./src/__main__.py +l >/dev/null || exit 1
    ./src/__main__.py +L >/dev/null || exit 1
    ./src/__main__.py -A >/dev/null || exit 1
    ./src/__main__.py +A >/dev/null || exit 1
    ./src/__main__.py -B >/dev/null || exit 1
    ./src/__main__.py -of standing >/dev/null || exit 1
    # +f/-F exercise the "extra" tier (extratigers/), which is empty as of
    # v0.1.1 -- re-add once a real extra tiger exists to test against.
    ./src/__main__.py -o -F standing >/dev/null || exit 1
    echo test | ./src/__main__.py -f standing >/dev/null || exit 1
    echo 'No error was thrown'
    
    ./dev/tests/test-everything || exit $?
    
    version=`./setup.py --version`
    if [ "$version" = 'Tigersay '"$1"' installer' ]; then
	git tag -s "$@" && git checkout "$1" && git push --tags -u origin "$1"
    else
	echo 'Setup script reports. '"$version"
	echo 'This is not consistent with desired tag version: '"$1"
	echo 'Make sure the version is correct in setup.py and that all change logs are up to date'
    fi
}


[ "$0" = './dist.sh' ] && cd ..
"$@"

