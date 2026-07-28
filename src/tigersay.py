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
'''
from common import *
from backend import *
from balloon import *
from spellocorrecter import *
from ucs import *
from kms import *
import lists
from metadata import *



class Tigersay():
    '''
    This is the mane class of tigersay
    '''
    
    def __init__(self):
        '''
        Constructor
        '''
        
        # The user's home directory
        self.HOME = os.environ['HOME'] if 'HOME' in os.environ else ''
        if len(self.HOME) == 0:
            os.environ['HOME'] = self.HOME = os.path.expanduser('~')
        
        
        ## Load extension and configurations via tigersayrc
        for file in ('$XDG_CONFIG_HOME/tigersay/tigersayrc', '$HOME/.config/tigersay/tigersayrc', '$HOME/.tigersayrc', '/etc/tigersayrc'):
            file = self.__parseFile(file)
            if (file is not None) and os.path.exists(file):
                with open(file, 'rb') as tigersayrc:
                    code = tigersayrc.read().decode('utf8', 'replace') + '\n'
                    env = os.environ
                    code = compile(code, file, 'exec')
                    exec(code)
                break
        
        self.HOME = os.environ['HOME'] if 'HOME' in os.environ else '' # in case ~/.tigersayrc changes it
        if len(self.HOME) == 0:
            os.environ['HOME'] = self.HOME = os.path.expanduser('~')
        
        
        # Whether any unrecognised options was parsed, this should be set by the invoker before run()
        self.unrecognised = False
        
        
        # Whether the program is execute in Linux VT (TTY)
        self.linuxvt = ('TERM' in os.environ) and (os.environ['TERM'] == 'linux')
        
        # Whether the script is executed as tigerthink
        self.isthink = self.__isTigerthink()
        
        
        # Whether stdin is piped
        self.pipelinein = not sys.stdin.isatty()
        
        # Whether stdout is piped
        self.pipelineout = not sys.stdout.isatty()
        
        # Whether stderr is piped
        self.pipelineerr = not sys.stderr.isatty()
        
        
        # Whether KMS is used
        self.usekms = KMS.usingKMS(self.linuxvt)
        
        
        # Mode string that modifies or adds $ variables in the tiger image
        self.mode = ''
        
        
        # The directories where tiger files are stored, ttytigers/ are used if the terminal is Linux VT (also known as TTY) and not with KMS
        self.xtigerdirs = self.__getShareDirectories('tigers/')
        self.vttigerdirs = self.__getShareDirectories('ttytigers/')
        
        # The directories where tiger files are stored, extrattytigers/ are used if the terminal is Linux VT (also known as TTY) and not with KMS
        self.extraxtigerdirs = self.__getShareDirectories('extratigers/')
        self.extravttigerdirs = self.__getShareDirectories('extrattytigers/')
        
        # The directories where quotes files are stored
        self.quotedirs = self.__getShareDirectories('quotes/')
        
        # The directories where balloon style files are stored
        self.balloondirs = self.__getShareDirectories('balloons/')
        
        # ucsmap files
        self.ucsmaps = self.__getShareDirectories('ucsmap/')
    
    
    @classmethod
    def __parseFile(cls, file):
        '''
        Parse a file name encoded with environment variables
        
        @param   file  The encoded file name
        @return        The target file name, None if the environment variables are not declared
        '''
        if '$' in file:
            buf = ''
            esc = False
            var = None
            for c in file:
                if esc:
                    buf += c
                    esc = False
                elif var is not None:
                    if c == '/':
                        var = os.environ[var] if var in os.environ else ''
                        if len(var) == 0:
                            return None
                        buf += var + c
                        var = None
                    else:
                        var += c
                elif c == '$':
                    var = ''
                elif c == '\\':
                    esc = True
                else:
                    buf += c
            return buf
        return file

    
    @classmethod
    def __getShareDirectories(cls, directory):
        '''
        Gets existing unique /share directories
        
        @param   directory:str  The directory base name
        @return  :list<str>     Absolute directory names
        '''
        appendset = set()
        rc = []
        _tigerdirs = cls.__share(directory)
        for tigerdir in _tigerdirs:
            if (tigerdir is not None) and os.path.isdir(tigerdir) and (tigerdir not in appendset):
                rc.append(tigerdir)
                appendset.add(tigerdir)
        return rc
    
    
    @classmethod
    def __share(cls, file):
        '''
        Gets /share files
        
        @param   file:str    The file base name
        @return  :list<str>  Absolute file names
        '''
        def cat(a, b):
            if a is None:
                return None
            return a + b
        # TODO use only ./ in development mode
        return [cat(cls.__parseFile(item), file) for item in [
                '$XDG_DATA_HOME/tigersay/',
                '$HOME/.local/share/tigersay/',
                '/usr/share/tigersay/'
               ]]
    
    
    @classmethod
    def __isTigerthink(cls):
        '''
        Check if tigerthink is executed
        '''
        isthink = sys.argv[0]
        if os.sep in isthink:
            isthink = isthink[isthink.rfind(os.sep) + 1:]
        if os.extsep in isthink:
            isthink = isthink[:isthink.find(os.extsep)]
        isthink = isthink.endswith('think')
        return isthink
    
    
    
    def run(self, args):
        '''
        Starts the part of the program the arguments indicate
        
        @param  args:ArgParser  Parsed command line arguments
        '''
        if (args.argcount == 0) and not self.pipelinein:
            args.help()
            exit(254)
            return
        self.args = args;
        
        ## Emulate termial capabilities
        if   self.__test_nfdnf('-X'):  (self.linuxvt, self.usekms) = (False, False)
        elif self.__test_nfdnf('-V'):  (self.linuxvt, self.usekms) = (True, False)
        elif self.__test_nfdnf('-K'):  (self.linuxvt, self.usekms) = (True, True)
        self.tigerdirs      = self.vttigerdirs      if self.linuxvt and not self.usekms else self.xtigerdirs
        self.extratigerdirs = self.extravttigerdirs if self.linuxvt and not self.usekms else self.extraxtigerdirs
        
        ## Variadic variants of -f, -q &c
        for sign in ('-', '+'):
            for letter in ('f', 'F', 'q', 'Q'):
                ssl = sign + sign + letter
                sl = sign + letter
                if (ssl in args.opts) and (args.opts[ssl] is not None):
                    if args.opts[sl] is not None:  args.opts[sl] += args.opts[ssl]
                    else:                          args.opts[sl]  = args.opts[ssl]
        
        ## Save whether standard or extra tigers are used
        self.usingstandard = self.__test_nfdnf('-f', '-F', '-q') # -Q
        self.usingextra    = self.__test_nfdnf('+f', '-F') # +q -Q
        
        ## Run modes
        if   self.__test_nfdnf('-h'):                                     args.help()
        elif self.__test_nfdnf('+h'):                                     args.help(True)
        elif self.__test_nfdnf('-v'):                                     self.version()
        elif self.__test_nfdnf('--quoters'):                              self.quoters(True, False)
        elif self.__test_nfdnf('--Onelist', ('--onelist', '++onelist')):  self.onelist(True, True)
        elif self.__test_nfdnf('--onelist'):                              self.onelist(True, False)
        elif self.__test_nfdnf('++onelist'):                              self.onelist(False, True)
        elif self.__test_nfdnf('+A', ('-L', '+L')):                       self.linklist(); self.__extratigers(); self.linklist()
        elif self.__test_nfdnf('-A', ('-l', '+l')):                       self.list(); self.__extratigers(); self.list()
        elif self.__test_nfdnf('-L'):                                     self.linklist()
        elif self.__test_nfdnf('-l'):                                     self.list()
        elif self.__test_nfdnf('+L'):                                     self.__extratigers(); self.linklist()
        elif self.__test_nfdnf('+l'):                                     self.__extratigers(); self.list()
        elif self.__test_nfdnf('-B'):                                     self.balloonlist()
        else:
            self.__run()
    
    
    def __test_nfdnf(self, *keys):
        '''
        Test arguments written in negation-free disjunctive normal form
        
        @param   keys:*(str|itr<str>)  A list of keys and set of keys, any of which must exists, a set of keys only passes if all of those exists
        @return  :bool                 Whether the check passed
        '''
        for key in keys:
            if isinstance(key, str):
                if self.args.opts[key] is not None:
                    return True
            else:
                for skey in key:
                    if self.args.opts[skey] is None:
                        return False
                return True
        return False
    
    
    def __run(self):
        '''
        Run the important part of the program, the tiger
        '''
        ## Colouring features
        if self.__test_nfdnf('--colour-tiger'):
            self.mode += '\033[' + ';'.join(self.args.opts['--colour-tiger']) + 'm'
        else:
            self.mode += '\033[0m'
        if self.__test_nfdnf('+c'):
            for part in ('msg', 'link', 'bubble'):
                if self.args.opts['--colour-' + part] is None:
                    self.args.opts['--colour-' + part] = self.args.opts['+c']
        
        ## Other extra features
        self.__besttiger(self.args)
        self.__ucsremap(self.args)
        if self.__test_nfdnf('-o'):
            self.mode += '$/= $$\\= $'
            self.args.message = ''
            self.tigeronly = True
        else:
            self.tigeronly = False
        if self.__test_nfdnf('-i', '+i'):
            self.args.message = ''
        self.restriction = self.args.opts['-r']
        
        ## The stuff
        if not self.unrecognised:
            self.printTiger(self.args)
        else:
            self.args.help()
            exit(255)
    
    
    
    ##############################################
    ## Methods that run before the mane methods ##
    ##############################################
    
    def __extratigers(self):
        '''
        Use extra tigers
        '''
        ## Change tigerdir to extratigerdir
        self.tigerdirs[:] = self.extratigerdirs
        self.quotedirs[:] = [] ## TODO +q
    
    
    def __besttiger(self, args):
        '''
        Use best.tiger if nothing else is set
        
        @param  args:ArgParser     Parsed command line arguments
        '''
        ## Set best.tiger as the tiger to display if none is selected
        def test(keys, strict):
            if strict:
                for key in keys:
                    if (args.opts[key] is not None) and (len(args.opts[key]) != 0):
                        return False
            else:
                for key in keys:
                    if args.opts[key] is not None:
                        return False
            return True
        keys = ['-f', '+f', '-F', '-q'] ## TODO +q -Q
        if test(keys, False):
            for tigerdir in self.tigerdirs:
                if os.path.isfile(tigerdir + 'best.tiger') or os.path.islink(tigerdir + 'best.tiger'):
                    tiger = os.path.realpath(tigerdir + 'best.tiger') # Canonical path
                    if test(keys, True):
                        args.opts['-f'] = [tiger]
                    else:
                        for key in keys:
                            if test(key, True):
                                args.opts[key] = [tiger]
                    break
    
    
    def __ucsremap(self, args):
        '''
        Apply tiger name remapping to args according to UCS settings
        
        @param  args:ArgParser  Parsed command line arguments
        '''
        ## Read UCS configurations
        env_ucs = os.environ['TIGERSAY_UCS_ME'] if 'TIGERSAY_UCS_ME' in os.environ else ''
        ucs_conf = 0
        if   env_ucs in ('yes',    'y', '1'):  ucs_conf = 1
        elif env_ucs in ('harder', 'h', '2'):  ucs_conf = 2
        
        ## Stop UCS is not used
        if ucs_conf == 0:
            return
        
        ## Read all lines in all UCS → ASCII map files
        maplines = []
        for ucsmap in self.ucsmaps:
            if os.path.isfile(ucsmap):
                with open(ucsmap, 'rb') as mapfile:
                    maplines += [line.replace('\n', '') for line in mapfile.read().decode('utf8', 'replace').split('\n')]
        
        ## Create UCS → ASCII mapping from read lines
        map = {}
        stripset = ' \t' # must be string, wtf! and way doesn't python's doc say so
        for line in maplines:
            if (len(line) > 0) and not (line[0] == '#'):
                s = line.index('→')
                ucs   = line[:s]    .strip(stripset)
                ascii = line[s + 1:].strip(stripset)
                map[ucs] = ascii
        
        ## Apply UCS → ASCII mapping to -f, +f, -F and -q arguments
        for flag in ('-f', '+f', '-F', '-q'): ## TODO +q -Q
            if args.opts[flag] is not None:
                for i in range(0, len(args.opts[flag])):
                    if args.opts[flag][i] in map:
                        args.opts[flag][i] = map[args.opts[flag][i]]
    
    
    #######################
    ## Auxiliary methods ##
    #######################
    
    def __ucsise(self, tigers, links = None):
        '''
        Apply UCS:ise tiger names according to UCS settings
        
        @param  tigers:list<str>      List of all tigers (of interrest)
        @param  links:map<str, str>?  Map to fill with simulated symlink tigers, may be `None`
        '''
        ## Read UCS configurations
        env_ucs = os.environ['TIGERSAY_UCS_ME'] if 'TIGERSAY_UCS_ME' in os.environ else ''
        ucs_conf = 0
        if   env_ucs in ('yes',    'y', '1'):  ucs_conf = 1
        elif env_ucs in ('harder', 'h', '2'):  ucs_conf = 2
        
        ## Stop UCS is not used
        if ucs_conf == 0:
            return
        
        ## Read all lines in all UCS → ASCII map files
        maplines = []
        for ucsmap in self.ucsmaps:
            if os.path.isfile(ucsmap):
                with open(ucsmap, 'rb') as mapfile:
                    maplines += [line.replace('\n', '') for line in mapfile.read().decode('utf8', 'replace').split('\n')]
        
        ## Create UCS → ASCII mapping from read lines
        map = {}
        stripset = ' \t' # must be string, wtf! and way doesn't python's doc say so
        for line in maplines:
            if not line.startswith('#'):
                s = line.index('→')
                ucs   = line[:s]    .strip(stripset)
                ascii = line[s + 1:].strip(stripset)
                map[ascii] = ucs
        
        ## Apply UCS → ASCII mapping to tigers, by alias if weak settings
        if ucs_conf == 1:
            for tiger in tigers:
                if tiger in map:
                    tigers.append(map[tiger])
                    if links is not None:
                        links[map[tiger]] = tiger
        else:
            for j in range(0, len(tigers)):
                if tigers[j] in map:
                    tigers[j] = map[tigers[j]]
    
    
    def __getTiger(self, selection, args, alt = False):
        '''
        Returns one file with full path and tigerquote that should be used, names is filter for names, also accepts filepaths
        
        @param   selection:(name:str, dirfiles:itr<str>, quote:bool)?  Parsed command line arguments as name–directories–quoting tubles:
                                                                           name:      The tiger name
                                                                           dirfiles:  Files, with the directory, in the tiger directories
                                                                           quote:     Whether to use tigerquotes
        @param   args:ArgParser                                        Parsed command line arguments
        @param   alt:bool                                              For method internal use...
        @return  (path, quote):(str, str?)                             The file name of a tiger, and the tigerquote that should be used if any
        '''
        ## If there is no selected tigers, choose all of them
        if (selection is None) or (len(selection) == 0):
            selection = [self.__selectAnytiger(args)]
        
        ## Select a random tiger of the choosen ones
        tiger = selection[random.randrange(0, len(selection))]
        if os.path.exists(tiger[0]):
            tigername = tiger[0].split(os.sep)[-1]
            if os.extsep in tigername:
                tigername = tigername[:tigername.rfind(os.extsep)]
            return (tiger[0], self.__getQuote(tigername, tiger[0]) if tiger[2] else None)
        else:
            possibilities = [f.split(os.sep)[-1][:-5] for f in tiger[1]]
            if tiger[0] not in possibilities:
                if not alt:
                    autocorrect = SpelloCorrecter(possibilities)
                    (alternatives, dist) = autocorrect.correct(tiger[0])
                    limit = os.environ['TIGERSAY_TYPO_LIMIT'] if 'TIGERSAY_TYPO_LIMIT' in os.environ else ''
                    limit = 5 if len(limit) == 0 else int(limit)
                    if (len(alternatives) > 0) and (dist <= limit):
                        (_, files, quote) = tiger
                        return self.__getTiger([(a, files, quote) for a in alternatives], True)
                printerr('I have never heard of anytiger named %s' % tiger[0]);
                if not self.usingstandard:
                    printerr('Use -f/-q or -F if it a MLP:FiM tiger');
                if not self.usingextra:
                    printerr('Have you tested +f or -F?');
                exit(252)
            else:
                file = tiger[1][possibilities.index(tiger[0])]
                return (file, self.__getQuote(tiger[0], file) if tiger[2] else None)
    
    
    def __selectAnytiger(self, args):
        '''
        Randomly select a tiger from all installed tigers
        
        @param   args:ArgParser                                 Parsed command line arguments
        @return  (name, dirfile, quote):(str, list<str>, bool)  The tiger name, tiger file with the directory, and whether to use tigerquotes
        '''
        quote    =  args.opts['-q'] is not None ## TODO +q -Q
        standard = (args.opts['-f'] is not None) or (args.opts['-F'] is not None) or (args.opts['-q'] is not None) ## TODO -Q
        extra    = (args.opts['+f'] is not None) or (args.opts['-F'] is not None) ## TODO +q -Q
        if not (standard or extra):
            standard = True
        tigerdirs = (self.tigerdirs if standard else []) + (self.extratigerdirs if extra else []);
        quoters  = self.__quoters() if standard and quote else None ## TODO +q -Q
        if (quoters is not None) and (len(quoters) == 0):
            printerr('Princess Celestia! All the tigers are mute!')
            exit(250)
        
        ## Get all tigers, with quotes
        oldtigers = {}
        self.__getAllTigers(standard, extra, oldtigers, quoters)
        
        ## Apply restriction
        tigers = self.__applyRestriction(oldtigers, tigerdirs)
        
        ## Select one tiger and set all information
        names = list(tigers.keys())
        if len(names) == 0:
            printerr('All the tigers are missing, call the Princess!')
            exit(249)
        tiger = names[random.randrange(0, len(names))]
        return (tiger, [tigers[tiger]], quote)
    
    
    def __getAllTigers(self, standard, extra, collection, quoters):
        '''
        Get tigers for a set of directories
        
        @param  standard:bool              Whether to include standard tigers
        @parma  extra:bool                 Whether to include extra tigers
        @param  collection:dict<str, str>  Collection of already found tigers, and collection for new tigers, maps to the tiger file
        @param  quoters:set<str>?          Tigers to limit to, or `None` to include all tigers
        '''
        if standard:
            self.__getTigers(self.tigerdirs, collection, quoters)
        if extra:
            self.__getTigers(self.extratigerdirs, collection, quoters)
    
    
    def __getTigers(self, directories, collection, quoters):
        '''
        Get tigers for a set of directories
        
        @param  directories:list<str>      Directories with tigers
        @param  collection:dict<str, str>  Collection of already found tigers, and collection for new tigers, maps to the tiger file
        @param  quoters:set<str>?          Tigers to limit to, or `None` to include all tigers
        '''
        for tigerdir in directories:
            for tigerfile in os.listdir(tigerdir):
                if endswith(tigerfile, '.tiger'):
                    tiger = tigerfile[:-5]
                    if (tiger not in collection) and ((quoters is None) or (tiger in quoters)):
                        collection[tiger] = tigerdir + tigerfile
    
    
    def __applyRestriction(self, oldtigers, tigerdirs):
        '''
        Restrict tigers
        
        @param   oldtigers:dict<str, str>  Collection of original tigers, maps to tiger file
        @param   tigerdirs:list<sr>         List of tiger directories
        @return  :dict<str, str>           Map from restricted tigers to tiger files
        '''
        ## Apply metadata restriction
        if self.restriction is not None:
            tigers = {}
            self.__applyMetadataRestriction(tigers, oldtigers, tigerdirs)
            if len(tigers) > 0:
                oldtigers = tigers
            
        ## Apply dimension restriction
        tigers = {}
        self.__applyDimensionRestriction(tigers, oldtigers, tigerdirs)
        if len(tigers) > 0:
            oldtigers = tigers
        
        return oldtigers
    
    
    def __applyMetadataRestriction(self, tigers, oldtigers, tigerdirs):
        '''
        Restrict to tigers by metadata
        
        @param  tigers:dict<str, str>     Collection to fill with restricted tigers, mapped to tiger file
        @param  oldtigers:dict<str, str>  Collection of original tigers, maps to tiger file
        @param  tigerdirs:list<sr>         List of tiger directories
        '''
        logic = Metadata.makeRestrictionLogic(self.restriction)
        for tigerdir in tigerdirs:
            for tiger in Metadata.restrictedTigers(tigerdir, logic):
                if (tiger in oldtigers) and not (tiger in tigers):
                    tigers[tiger] = tigerdir + tiger + '.tiger'
    
    
    def __applyDimensionRestriction(self, tigers, oldtigers, tigerdirs):
        '''
        Restrict to tigers by dimension
        
        @param  tigers:dict<str, str>     Collection to fill with restricted tigers, mapped to tiger file
        @param  oldtigers:dict<str, str>  Collection of original tigers, maps to tiger file
        @param  tigerdirs:list<sr>         List of tiger directories
        '''
        (termh, termw) = gettermsize()
        for tigerdir in tigerdirs:
            (fitw, fith) = (None, None)
            if os.path.exists(tigerdir + 'widths'):
                fitw = set()
                with open(tigerdir + 'widths', 'rb') as file:
                    Metadata.getFitting(fitw, termw, file)
            if os.path.exists(tigerdir + ('onlyheights' if self.tigeronly else 'heights')):
                fith = set()
                with open(tigerdir + ('onlyheights' if self.tigeronly else 'heights'), 'rb') as file:
                    Metadata.getFitting(fith, termh, file)
            for tigerfile in oldtigers.values():
                if tigerfile.startswith(tigerdir):
                    tiger = tigerfile[len(tigerdir) : -5]
                    if (fitw is None) or (tiger in fitw):
                        if (fith is None) or (tiger in fith):
                            tigers[tiger] = tigerfile
    
    
    def __getQuote(self, tiger, file):
        '''
        Select a quote for a tiger
        
        @param   tiger:str  The tiger name
        @param   file:str  The tiger's file name
        @return  :str      A quote from the tiger, with a failure fall back message
        '''
        quote = []
        if (os.path.dirname(file) + os.sep).replace(os.sep + os.sep, os.sep) in self.tigerdirs:
            realtiger = tiger
            if os.path.islink(file):
                realtiger = os.path.basename(os.path.realpath(file))
                if os.extsep in realtiger:
                    realtiger = realtiger[:realtiger.rfind(os.extsep)]
            quote = self.__quotes(tigers = [realtiger])
        if len(quote) == 0:
            quote = 'Zecora! Help me, I am mute!'
        else:
            quote = quote[random.randrange(0, len(quote))][1]
            printinfo('quote file: ' + quote)
            with open(quote, 'rb') as qfile:
                quote = qfile.read().decode('utf8', 'replace').strip()
        return quote
    
    
    def __quoters(self, tigerdirs = None, quotedirs = None):
        '''
        Returns a set with all tigers that have quotes and are displayable
        
        @param   tigerdirs:itr<str>?   The tiger directories to use
        @param   quotedirs:itr<str>?  The quote directories to use
        @return  :set<str>            All tigers that have quotes and are displayable
        '''
        if tigerdirs  is None:  tigerdirs  = self.tigerdirs
        if quotedirs is None:  quotedirs = self.quotedirs
        
        ## List all unique quote files
        quotes = []
        quoteshash = set()
        _quotes = []
        for quotedir in quotedirs:
            _quotes += [item[:item.index('.')] for item in os.listdir(quotedir)]
        for quote in _quotes:
            if not quote == '':
                if not quote in quoteshash:
                    quoteshash.add(quote)
                    quotes.append(quote)
        
        ## Create a set of all tigers that have quotes
        tigers = set()
        for tigerdir in tigerdirs:
            for tiger in os.listdir(tigerdir):
                if not tiger[0] == '.':
                    p = tiger[:-5] # remove .tiger
                    for quote in quotes:
                        if ('+' + p + '+') in ('+' + quote + '+'):
                            if not p in tigers:
                                tigers.add(p)
        
        return tigers
    
    
    def __quotes(self, tigerdirs = None, quotedirs = None, tigers = None):
        '''
        Returns a list with all (tiger, quote file) pairs
        
        @param   tigerdirs:itr<str>?        The tiger directories to use
        @param   quotedirs:itr<str>?       The quote directories to use
        @param   tigers:itr<str>?          The tigers to use
        @return  (tiger, quote):(str, str)  All tigers–quote file-pairs
        '''
        if tigerdirs  is None:  tigerdirs  = self.tigerdirs
        if quotedirs is None:  quotedirs = self.quotedirs
        
        ## Get all tigerquote files
        quotes = []
        for quotedir in quotedirs:
            quotes += [quotedir + item for item in os.listdir(quotedir)]
        
        ## Create list of all tiger–quote file-pairs
        rc = []
        if tigers is None:
            for tigerdir in tigerdirs:
                for tiger in os.listdir(tigerdir):
                    if endswith(tiger, '.tiger'):
                        p = tiger[:-5] # remove .tiger
                        for quote in quotes:
                            q = quote[quote.rindex('/') + 1:]
                            q = q[:q.rindex('.')]
                            if ('+' + p + '+') in ('+' + q + '+'):
                                rc.append((p, quote))
        else:
            for p in tigers:
                for quote in quotes:
                    q = quote[quote.rindex('/') + 1:]
                    q = q[:q.rindex('.')]
                    if ('+' + p + '+') in ('+' + q + '+'):
                        rc.append((p, quote))
        
        return rc
    
    
    
    #####################
    ## Listing methods ##
    #####################
    
    def list(self, tigerdirs = None):
        '''
        Lists the available tigers
        
        @param  tigerdirs:itr<str>?  The tiger directories to use
        '''
        lists.simplelist(self.tigerdirs if tigerdirs is None else tigerdirs,
                        self.__quoters(), lambda x : self.__ucsise(x))
    
    
    def linklist(self, tigerdirs = None):
        '''
        Lists the available tigers with alternatives inside brackets
        
        @param  tigerdirs:itr<str>  The tiger directories to use
        '''
        lists.linklist(self.tigerdirs if tigerdirs is None else tigerdirs,
                      self.__quoters(), lambda x, y : self.__ucsise(x, y))
    
    
    def onelist(self, standard = True, extra = False):
        '''
        Lists the available tigers on one column without anything bold or otherwise formated
        
        @param  standard:bool  Include standard tigers
        @param  extra:bool     Include extra tigers
        '''
        
        tiger_dirs = (self.tigerdirs if standard else []) + (self.extratigerdirs if extra else [])
        
        lists.onelist(tiger_dirs, self.__ucsise)
    
    
    def quoters(self, standard = True, extra = False):
        '''
        Lists with all tigers that have quotes and are displayable, on one column without anything bold or otherwise formated
        
        @param  standard:bool  Include standard tigers
        @param  extra:bool     Include extra tigers
        '''
        ## Get all quoters
        tigers = list(self.__quoters()) if standard else []
        
        ## And now the extra tigers
        if extra:
            self.__extratigers()
            tigers += list(self.__quoters())
        
        ## UCS:ise here
        self.__ucsise(tigers)
        tigers.sort()
        
        ## Print each one on a seperate line, but skip duplicates
        last = ''
        for tiger in tigers:
            if not tiger == last:
                last = tiger
                print(tiger)
    
    
    
    #####################
    ## Balloon methods ##
    #####################
    
    def balloonlist(self):
        '''
        Prints a list of all balloons
        '''
        lists.balloonlist(self.balloondirs, self.isthink)
    
    
    def __getBalloonPath(self, names, alt = False):
        '''
        Returns one file with full path, names is filter for style names, also accepts filepaths
        
        @param  names:list<str>  Balloons to choose from, may be `None`
        @param  alt:bool         For method internal use
        @param  :str             The file name of the balloon, will be `None` iff `names` is `None`
        '''
        ## Stop if there is no choosen balloon
        if names is None:
            return None
        
        ## Get all balloons
        balloons = {}
        for balloondir in self.balloondirs:
            for balloon in os.listdir(balloondir):
                balloonfile = balloon
                ## Use .think if running tigerthink, otherwise .say
                if self.isthink and endswith(balloon, '.think'):
                    balloon = balloon[:-6]
                elif (not self.isthink) and endswith(balloon, '.say'):
                    balloon = balloon[:-4]
                else:
                    continue
                
                ## Add the balloon if there is none with the same name
                if balloon not in balloons:
                    balloons[balloon] = balloondir + balloonfile
        
        ## Support for explicit balloon file names
        for name in names:
            if os.path.exists(name):
                balloons[name] = name
        
        ## Select a random balloon of the choosen ones
        balloon = names[random.randrange(0, len(names))]
        if balloon not in balloons:
            if not alt:
                autocorrect = SpelloCorrecter(self.balloondirs, '.think' if self.isthink else '.say')
                (alternatives, dist) = autocorrect.correct(balloon)
                limit = os.environ['TIGERSAY_TYPO_LIMIT'] if 'TIGERSAY_TYPO_LIMIT' in os.environ else ''
                limit = 5 if len(limit) == 0 else int(limit)
                if (len(alternatives) > 0) and (dist <= limit):
                    return self.__getBalloonPath(alternatives, True)
            printerr('That balloon style %s does not exist' % balloon)
            exit(251)
        else:
            return balloons[balloon]
    
    
    def __getBalloon(self, balloonfile):
        '''
        Creates the balloon style object
        
        @param   balloonfile:str  The file with the balloon style, may be `None`
        @return  :Balloon         Instance describing the balloon's style
        '''
        return Balloon.fromFile(balloonfile, self.isthink)
    
    
    
    ########################
    ## Displaying methods ##
    ########################
    
    def version(self):
        '''
        Prints the name of the program and the version of the program
        '''
        ## Prints the "tigersay $VERSION", if this is modified, ./dev/dist.sh must be modified accordingly
        print('%s %s' % ('tigersay', VERSION))
    
    
    def printTiger(self, args):
        '''
        Print the tiger with a speech or though bubble. message, tiger and wrap from args are used.
        
        @param  args:ArgParser  Parsed command line arguments
        '''
        ## Get the tiger
        selection = []
        self.__getSelectedTigers(args, selection)
        (tiger, quote) = self.__getTiger(selection, args)
        
        ## Get message and manipulate it
        msg = self.__getMessage(args, quote)
        msg = self.__colouriseMessage(args, msg)
        msg = self.__compressMessage(args, msg)
        
        ## Print info
        printinfo('tiger file: ' + tiger)
        
        ## Use PNG file as tiger file
        tiger = self.__useImage(tiger)
        
        ## If KMS is utilies, select a KMS tiger file and create it if necessary
        tiger = KMS.kms(tiger, self.HOME, self.linuxvt)
        
        ## If in Linux VT clean the terminal (See info/pdf-manual [Printing in TTY with KMS])
        if self.linuxvt:
            print('\033[H\033[2J', end='')
        
        ## Get width truncation and wrapping
        widthtruncation = self.__getWidthTruncation()
        messagewrap = self.__getMessageWrap(args)
        
        ## Get balloon object
        balloonfile = self.__getBalloonPath(args.opts['-b'] if args.opts['-b'] is not None else None)
        printinfo('balloon style file: ' + str(balloonfile))
        balloon = self.__getBalloon(balloonfile) if args.opts['-o'] is None else None
        
        ## Get hyphen style
        hyphen = self.__getHyphen(args)
        
        ## Link and balloon colouring
        linkcolour = self.__getLinkColour(args)
        ballooncolour = self.__getBalloonColour(args)
        
        ## Determine --info/++info settings
        minusinfo = args.opts['-i'] is not None
        plusinfo  = args.opts['+i'] is not None
        
        ## Run cowsay replacement
        backend = Backend(message = msg, tigerfile = tiger, wrapcolumn = messagewrap, width = widthtruncation, balloon = balloon,
                          hyphen = hyphen, linkcolour = linkcolour, ballooncolour = ballooncolour, mode = self.mode,
                          infolevel = 2 if plusinfo else (1 if minusinfo else 0))
        backend.parse()
        output = backend.output
        if output.endswith('\n'):
            output = output[:-1]
        
        ## Print the output, truncated on the height
        self.__printOutput(output)
    
    
    def __getSelectedTigers(self, args, selection):
        '''
        Get all selected tigers
        
        @param  args:ArgParser                                     Command line options
        @param  selection:list<(name:str, file:str, quotes:bool)>  List to fill with tuples of selected tiger names, tiger files and whether quotes are used
        '''
        (standard, extra) = ([], [])
        for tigerdir in self.tigerdirs:
            for tiger in os.listdir(tigerdir):
                if endswith(tiger, '.tiger'):
                    standard.append(tigerdir + tiger)
        for tigerdir in self.extratigerdirs:
            for tiger in os.listdir(tigerdir):
                if endswith(tiger, '.tiger'):
                    extra.append(tigerdir + tiger)
        both = standard + extra
        for (opt, tigers, quotes) in [('-f', standard, False), ('+f', extra, False), ('-F', both, False), ('-q', standard, True)]: ## TODO +q -Q
            if args.opts[opt] is not None:
                for tiger in args.opts[opt]:
                    selection.append((tiger, tigers, quotes))
    
    
    def __getMessage(self, args, quote):
        '''
        Get message and remove tailing whitespace from stdin (but not for each line)
        
        @param   args:ArgParser  Command line options
        @param   quote:str?      The quote, or `None` if none
        @return  :str            The message
        '''
        if quote is not None:
            return quote
        if args.message is None:
            return ''.join(sys.stdin.readlines()).rstrip()
        return args.message
    
    
    def __colouriseMessage(self, args, msg):
        '''
        Colourise message if option is set
        
        @param   args:ArgParser  Command line options
        @param   msg:str         The message
        @return  :str            The message colourised
        '''
        if args.opts['--colour-msg'] is not None:
            msg = '\033[' + ';'.join(args.opts['--colour-msg']) + 'm' + msg
        return msg
    
    
    def __compressMessage(self, args, msg):
        '''
        This algorithm should give some result as cowsay's, if option is set
        
        @param   args:ArgParser  Command line options
        @param   msg:str         The message
        @return  :str            The message compressed
        '''
        if args.opts['-c'] is None:
            return msg
        buf = ''
        last = ' '
        CHARS = '\t \n'
        for c in msg:
            if (c in CHARS) and (last in CHARS):
                if last == '\n':
                    buf += last
                last = c
            else:
                buf += c
                last = c
        msg = buf.strip(CHARS)
        buf = ''
        for c in msg:
            if (c != '\n') or (last != '\n'):
                buf += c
                last = c
        return buf.replace('\n', '\n\n')
    
    
    def __useImage(self, tiger):
        '''
        Convert image to the tigersay format if it is a regular image
        
        @param   tiger:str  The tiger file
        @return  :str      The new tiger file, or the old if it was already in the tigersay format
        '''
        if endswith(tiger.lower(), '.png'):
            tiger = '\'' + tiger.replace('\'', '\'\\\'\'') + '\''
            pngcmd = 'tigertool --import image --file %s --balloon n --export tigersay --platform %s --balloon y'
            pngcmd %= (tiger, ('linux' if self.linuxvt else 'xterm')) # XXX xterm should be haiku in Haiku
            pngpipe = os.pipe()
            Popen(pngcmd, stdout=os.fdopen(pngpipe[1], 'w'), shell=True).wait()
            tiger = '/proc/' + str(os.getpid()) + '/fd/' + str(pngpipe[0])
        return tiger
    
    
    def __getWidthTruncation(self):
        '''
        Gets the width trunction setting
        
        @return  :int?  The column the truncate the output at, or `None` to not truncate it
        '''
        env_width = os.environ['TIGERSAY_FULL_WIDTH'] if 'TIGERSAY_FULL_WIDTH' in os.environ else None
        if env_width is None:  env_width = 'auto'
        return gettermsize()[1] if env_width not in ('yes', 'y', '1') else None
    
    
    def __getMessageWrap(self, args):
        '''
        Gets the message balloon wrapping column
        
        @param   args:ArgParser  Command line options
        @return  :int?           The message balloon wrapping column, or `None` if disabled
        '''
        messagewrap = 65
        if (args.opts['-W'] is not None) and (len(args.opts['-W'][0]) > 0):
            messagewrap = args.opts['-W'][0]
            if messagewrap[0] in 'nmsNMS': # m is left to n on QWERTY and s is left to n on Dvorak
                messagewrap = None
            elif messagewrap[0] in 'iouIOU': # o is left to i on QWERTY and u is right to i on Dvorak
                messagewrap = gettermsize()[1]
            else:
                messagewrap = int(args.opts['-W'][0])
        return messagewrap
    
    
    def __getHyphen(self, args):
        '''
        Gets the hyphen to use a at hyphenation
        
        @param   args:ArgParser  Command line options
        @return  :str            The hyphen string to use at hyphenation
        '''
        hyphen = os.environ['TIGERSAY_WRAP_HYPHEN'] if 'TIGERSAY_WRAP_HYPHEN' in os.environ else None
        if (hyphen is None) or (len(hyphen) == 0):
            hyphen = '-'
        hyphencolour = ''
        if args.opts['--colour-wrap'] is not None:
            hyphencolour = '\033[' + ';'.join(args.opts['--colour-wrap']) + 'm'
        return '\033[31m' + hyphencolour + hyphen
    
    
    def __getLinkColour(self, args):
        '''
        Gets the colour of balloon links
        
        @param   args:ArgParser  Command line options
        @return  :str            The colour of balloon links
        '''
        linkcolour = ''
        if args.opts['--colour-link'] is not None:
            linkcolour = '\033[' + ';'.join(args.opts['--colour-link']) + 'm'
        return linkcolour
    
    
    def __getBalloonColour(self, args):
        '''
        Gets the colour of balloons
        
        @param   args:ArgParser  Command line options
        @return  :str            The colour of balloons
        '''
        ballooncolour = ''
        if args.opts['--colour-bubble'] is not None:
            ballooncolour = '\033[' + ';'.join(args.opts['--colour-bubble']) + 'm'
        return ballooncolour
    
    
    def __printOutput(self, output):
        '''
        Print the output, but truncate it on the height
        
        @param  output:str  The output truncated on the width but not on the height
        '''
        ## Load height trunction settings
        env_bottom = os.environ['TIGERSAY_BOTTOM'] if 'TIGERSAY_BOTTOM' in os.environ else None
        if env_bottom is None:  env_bottom = ''
        
        env_height = os.environ['TIGERSAY_TRUNCATE_HEIGHT'] if 'TIGERSAY_TRUNCATE_HEIGHT' in os.environ else None
        if env_height is None:  env_height = ''
        
        env_lines = os.environ['TIGERSAY_SHELL_LINES'] if 'TIGERSAY_SHELL_LINES' in os.environ else None
        if (env_lines is None) or (env_lines == ''):  env_lines = '2'
        
        ## Print the output, truncated on height if so set
        lines = gettermsize()[0] - int(env_lines)
        if self.linuxvt or (env_height in ('yes', 'y', '1')):
            if env_bottom in ('yes', 'y', '1'):
                for line in output.split('\n')[: -lines]:
                    print(line)
            else:
                for line in output.split('\n')[: lines]:
                    print(line)
        else:
            print(output)

