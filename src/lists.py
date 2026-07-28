#!/usr/bin/env python3
# -*- coding: utf-8 -*-

'''
tigersay - Tigersay, cowsay reimplementation for tigers

Copyright (C) 2012-2016  Erkin Batu Altunbaş et al.


This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.


If you intend to redistribute tigersay or a fork of it commercially,
it contains aggregated images, some of which may not be commercially
redistribute, you would be required to remove those. To determine
whether or not you may commercially redistribute an image make use
that line ‘FREE: yes’, is included inside the image between two ‘$$$’
lines and the ‘FREE’ is and upper case and directly followed by
the colon.


File listing functions.
'''


from ucs import *
import itertools


def _columnise_list(items: list, available_width: int, length_fn: callable, separation : int = 2):
    """
    From a list of items, produce a list of columns. Each columns is a list of tuples. Each tuple contains the element and a an int, specifying how much shorter the element is compared to the column width. 
    
    :param items: A list of items.
    :param available_width: The maximum with available horizontally for the items.
    :param length_fn: Function that is called to compute an element's width.
    :param separation: Amount of space to insert between columns. 
    """
    
    num_items = len(items)
    items_with_length = [(i, length_fn(i)) for i in items]
    max_item_length = max(i for _, i in items_with_length)
    
    # Make at least one column to handle very narrow terminals.
    num_columns = max((available_width + separation) // (max_item_length + separation), 1)
    column_length = (num_items - 1) // num_columns + 1
    
    items_with_spacing = [(i, max_item_length - l + separation) for i, l in items_with_length]
    
    return [items_with_spacing[i:i + column_length] for i in range(0, num_items, column_length)]


def _print_columnised(items):
    '''
    Columnise a list and prints it
    
    @param  tigers:list<(str, str)>  All items to list, each item should have to elements: unformatted name, formatted name.
    '''
    ## Get terminal width
    _, term_width = gettermsize()
    
    columns = _columnise_list(
        sorted(items, key = lambda x: x[0]),
        term_width,
        lambda x: UCS.dispLen(x[0]))
    
    for row in itertools.zip_longest(*columns):
        def iter_parts():
            spacing = 0
            
            for cell in row:
                if cell:
                    # Yield this here to prevent whitespace to be printed after the last column.
                    yield ' ' * spacing
                    
                    (_, item), spacing = cell
                    
                    yield item
        
        print(''.join(iter_parts()))
    
    print()


def _get_file_list(dir_path : str, extension : str):
    """
    Return a list of files in the specified directory with have the specified file name extension.
    
    :param dir_path: Path to the directory.
    :param extension: The allowed file name extension.
    """
    
    return [i[:-len(extension)] for i in os.listdir(dir_path) if endswith(i, extension)]


def simplelist(tigerdirs, quoters = [], ucsiser = None):
    '''
    Lists the available tigers
    
    @param  tigerdirs:itr<str>          The tiger directories to use
    @param  quoters:__in__(str)→bool   Set of tigers that of quotes
    @param  ucsiser:(list<str>)?→void  Function used to UCS:ise names
    '''
    for tigerdir in tigerdirs: # Loop tigerdirs
        ## Get all tigers in the directory
        tigers = _get_file_list(tigerdir, '.tiger')
        
        print()
        
        ## UCS:ise tiger names, they are already sorted
        if ucsiser is not None:
            ucsiser(tigers)
        
        ## If ther directory is not empty print its name and all tigers, columnised
        if len(tigers) == 0:
            continue
        print('\033[1mtigers located in ' + tigerdir + '\033[21m')
        _print_columnised([(tiger, '\033[1m' + tiger + '\033[21m' if tiger in quoters else tiger) for tiger in tigers])


def linklist(tigerdirs = None, quoters = [], ucsiser = None):
    '''
    Lists the available tigers with alternatives inside brackets
    
    @param  tigerdirs:itr<str>                        The tiger directories to use
    @param  quoters:__in__(str)→bool                  Set of tigers that of quotes
    @param  ucsiser:(list<str>, map<str, str>)?→void  Function used to UCS:ise names
    '''
    
    for tigerdir in tigerdirs: # Loop tigerdirs
        ## Get all tiger files in the directory
        tigers = _get_file_list(tigerdir, '.tiger')
        
        ## If there are no tigers in the directory skip to next directory, otherwise, print the directories name
        if len(tigers) == 0:
            continue
        print('\033[1mtigers located in ' + tigerdir + '\033[21m')
        
        ## UCS:ise tiger names
        pseudolinkmap = {}
        if ucsiser is not None:
            ucsiser(tigers, pseudolinkmap)
        
        ## Create target–link-pair, with `None` as link if the file is not a symlink or in `pseudolinkmap`
        pairs = []
        for tiger in tigers:
            if tiger in pseudolinkmap:
                pairs.append((tiger, pseudolinkmap[tiger] + '.tiger'));
            else:
                pairs.append((tiger, os.path.realpath(tigerdir + tiger + '.tiger') if os.path.islink(tigerdir + tiger + '.tiger') else None))
        
        ## Create map from source tiger to alias tigers for each tiger
        tigermap = {}
        for pair in pairs:
            if (pair[1] is None) or (pair[1] == ''):
                if pair[0] not in tigermap:
                    tigermap[pair[0]] = []
            else:
                target = pair[1][:-6]
                if '/' in target:
                    target = target[target.rindex('/') + 1:]
                if target in tigermap:
                    tigermap[target].append(pair[0])
                else:
                    tigermap[target] = [pair[0]]
        
        ## Create list of source tigers concatenated with alias tigers in brackets
        tigers = {}
        for tiger in tigermap:
            w = UCS.dispLen(tiger)
            item = '\033[1m' + tiger + '\033[21m' if (tiger in quoters) else tiger
            syms = tigermap[tiger]
            syms.sort()
            if len(syms) > 0:
                w += 2 + len(syms)
                item += ' ('
                first = True
                for sym in syms:
                    w += UCS.dispLen(sym)
                    if first:  first = False
                    else:      item += ' '
                    item += '\033[1m' + sym + '\033[21m' if (sym in quoters) else sym
                item += ')'
            tigers[(item.replace('\033[1m', '').replace('\033[21m', ''), item)] = w
        
        ## Print the tigers, columnised
        _print_columnised(list(tigers))


def onelist(tiger_dirs, ucsiser):
    '''
    Lists the available tigers on one column without anything bold or otherwise formated
    
    @param  tiger_dirs:itr<str>        List of directories to search for tigers
    @param  ucsiser:(list<str>)→void  Function used to UCS:ise names
    '''
    ## Get all tiger files
    tigers = [name for dir in tiger_dirs for name in _get_file_list(dir, '.tiger')]
    
    ## UCS:ise and sort
    ucsiser(tigers)
    tigers.sort()
    
    ## Print each one on a seperate line, but skip duplicates
    last = ''
    for tiger in tigers:
        if not tiger == last:
            last = tiger
            print(tiger)


def balloonlist(balloondirs, isthink):
    '''
    Prints a list of all balloons
    
    @param  balloondirs:itr<str>  The balloon directories to use
    @param  isthink:bool          Whether the tigerthink command is used
    '''
    
    extension = '.think' if isthink else '.say'
    
    ## Get all balloons
    balloonset = set(j for i in balloondirs for j in _get_file_list(i, extension))
    
    ## Print all balloos, columnised
    _print_columnised([(balloon, balloon) for balloon in balloonset])
