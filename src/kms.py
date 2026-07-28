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



KMS_VERSION = '2'
'''
KMS support version constant
'''



class KMS():
    '''
    KMS support utilisation
    '''
    
    @staticmethod
    def usingKMS(linuxvt):
        '''
        Identifies whether KMS support is utilised
        
        @param   linuxvt:bool  Whether Linux VT is used
        @return  :bool         Whether KMS support is utilised
        '''
        ## KMS is not utilised if Linux VT is not used
        if not linuxvt:
            return False
        
        ## If the palette string is empty KMS is not utilised
        return KMS.__getKMSPalette() != ''
    
    
    @staticmethod
    def __parseKMSCommand():
        '''
        Parse the KMS palette command stored in the environment variables
        
        @return  :str?  The KMS palette, `None` if none
        '''
        env_kms_cmd = os.environ['TIGERSAY_KMS_PALETTE_CMD'] if 'TIGERSAY_KMS_PALETTE_CMD' in os.environ else None
        if (env_kms_cmd is not None) and (not env_kms_cmd == ''):
            env_kms = Popen(shlex.split(env_kms_cmd), stdout=PIPE, stdin=sys.stderr).communicate()[0].decode('utf8', 'replace')
            if env_kms[-1] == '\n':
                env_kms = env_kms[:-1]
                return env_kms
        return None
    
    
    @staticmethod
    def __getKMSPalette():
        '''
        Get the KMS palette
        
        @return  :str  The KMS palette
        '''
        ## Read the TIGERSAY_KMS_PALETTE environment variable
        env_kms = os.environ['TIGERSAY_KMS_PALETTE'] if 'TIGERSAY_KMS_PALETTE' in os.environ else None
        if env_kms is None:
            env_kms = ''
        
        ## Read the TIGERSAY_KMS_PALETTE_CMD environment variable, and run it
        env_kms_cmd = KMS.__parseKMSCommand()
        if env_kms_cmd is not None:
            env_kms = env_kms_cmd
        
        return env_kms
    
    
    @staticmethod
    def __getCacheDirectory(home):
        '''
        Gets the KMS change directory, and creates it if it does not exist
        
        @param   home:str                        The user's home directory
        @return  (cachedir, shared):(str, bool)  The cache directory and whether it is user shared
        '''
        cachedir = '/var/cache/tigersay'
        shared = True
        if not os.path.isdir(cachedir):
            cachedir = home + '/.cache/tigersay'
            shared = False
            if not os.path.isdir(cachedir):
                os.makedirs(cachedir)
        return (cachedir, shared)
    
    
    @staticmethod
    def __isCacheOld(cachedir):
        '''
        Gets whether the cache is old
        
        @param   cachedir:str  The cache directory
        @return                Whether the cache is old
        '''
        newversion = False
        if not os.path.isfile(cachedir + '/.version'):
            newversion = True
        else:
            with open(cachedir + '/.version', 'rb') as cachev:
                if cachev.read().decode('utf8', 'replace').replace('\n', '') != KMS_VERSION:
                    newversion = True
        return newversion
    
    
    @staticmethod
    def __cleanCache(cachedir):
        '''
        Clean the cache directory
        
        @param  cachedir:str  The cache directory
        '''
        for cached in os.listdir(cachedir):
            cached = cachedir + '/' + cached
            if os.path.isdir(cached) and not os.path.islink(cached):
                shutil.rmtree(cached, False)
            else:
                os.remove(cached)
        with open(cachedir + '/.version', 'w+') as cachev:
            cachev.write(KMS_VERSION)
            if shared:
                try:
                    os.chmod(cachedir + '/.version', 0o7777)
                except:
                    pass
    
    
    @staticmethod
    def __createKMSTiger(tiger, kmstiger, cachedir, palette, shared):
        '''
        Create KMS tiger
        
        @param  tiger:str      Choosen tiger file
        @param  kmstiger:str   The KMS tiger file
        @param  cachedir:str  The cache directory
        @param  palette:str   The palette
        @parma  shared:str    Whether shared cache is used
        '''
        ## kmstiger directory
        kmstigerdir = kmstiger[:kmstiger.rindex('/')]
        
        ## Change file names to be shell friendly
        _kmstiger  = '\'' +  kmstiger.replace('\'', '\'\\\'\'') + '\''
        _tiger     = '\'' +     tiger.replace('\'', '\'\\\'\'') + '\''
        _cachedir = '\'' + cachedir.replace('\'', '\'\\\'\'') + '\''
        
        ## Create kmstiger
        if not os.path.isdir(kmstigerdir):
            os.makedirs(kmstigerdir)
            if shared:
                Popen('chmod -R 7777 -- %s/kmstigers' % _cachedir, shell=True).wait()
        opts = '--balloon n --left - --right - --top - --bottom -'
        tigertoolcmd = 'tigertool --import tigersay --file %%s %s --export tigersay --file %%s --platform linux %s' % (opts, opts)
        tigertoolcmd += ' --colourful y --fullcolour y --palette %s'
        if not os.system(tigertoolcmd % (_tiger, _kmstiger, palette)) == 0:
            printerr('Unable to run tigertool successfully, you need util-say>=3 for KMS support')
            exit(1)
        if shared:
            try:
                os.chmod(kmstiger, 0o7777)
            except:
                pass
    
    
    @staticmethod
    def kms(tiger, home, linuxvt):
        '''
        Returns the file name of the input tiger converted to a KMS tiger, or if KMS is not used, the input tiger itself
        
        @param   tiger:str      Choosen tiger file
        @param   home:str      The home directory
        @param   linuxvt:bool  Whether Linux VT is used
        @return  :str          Tiger file to display
        '''
        ## If not in Linux VT, return the tiger as is
        if not linuxvt:
            return tiger
        
        ## Get KMS palette
        env_kms = KMS.__getKMSPalette()
        
        ## If not using KMS, return the tiger as is
        if env_kms == '':
            return tiger
        
        ## Store palette string and a clone with just the essentials
        palette = env_kms
        palettefile = env_kms.replace('\033]P', '')
        
        ## Get and if necessary make cache directory
        (cachedir, shared) = KMS.__getCacheDirectory(home)
        
        ## KMS support version control, clean everything if not matching
        if KMS.__isCacheOld(cachedir):
            KMS.__cleanCache(cachedir)
        
        ## Get kmstiger directory and kmstiger file
        kmstigers = cachedir + '/kmstigers/' + palettefile
        kmstiger = kmstigers + '/' + tiger
        
        ## If the kmstiger is missing, create it
        if not os.path.isfile(kmstiger):
            KMS.__createKMSTiger(tiger, kmstiger, cachedir, palette, shared)
        
        return kmstiger

