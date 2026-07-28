#!/usr/bin/env bash

en="en_GB-ise-w_accents"

info()
{
    if [ -f "./manuals/tigersay.texinfo" ]; then
	aspell --lang="$en" check "./manuals/tigersay.texinfo"
        git add "./manuals/tigersay.texinfo"
    elif [ -f "../manuals/tigersay.texinfo" ]; then
	aspell --lang="$en" check "../manuals/tigersay.texinfo"
        git add "../manuals/tigersay.texinfo"
    else
	echo "spell.sh: unable to find document: tigersay.texinfo" >&2
	exit -1
    fi
}


man()
{
    lang="$1"
    langarg="$1"
    if [ ! "$lang" = "" ]; then
	lang=".$lang"
    else
	langarg="$en"
    fi
    
    if [ -f "./manuals/manpage${lang}.6" ]; then
	aspell --lang="${langarg}" check "./manuals/manpage${lang}.6"
	git add "./manuals/manpage${lang}.6"
    elif [ -f "../manuals/manpage${lang}.6" ]; then
	aspell --lang="${langarg}" check "../manuals/manpage${lang}.0"
	git add "../manuals/manpage${lang}.6"
    else
	echo "spell.sh: unable to find document: manpage${lang}.6" >&2
	exit -1
    fi
}


"$@"
