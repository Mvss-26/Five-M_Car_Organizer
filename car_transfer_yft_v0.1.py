from pathlib import Path
import os,re,shutil,logging,time
logging.basicConfig(filename='carfile',level=logging.DEBUG,format='%(message)s')
#logging.disable(logging.DEBUG)


fxmanifest = '''

fx_version 'adamant'
game 'gta5'
 
files {
    'data/**/*.meta'
}

data_file 'VEHICLE_LAYOUTS_FILE' 'data/**/vehiclelayouts.meta'
data_file 'HANDLING_FILE' 'data/**/handling.meta'
data_file 'VEHICLE_METADATA_FILE' 'data/**/vehicles.meta'
data_file 'CARCOLS_FILE' 'data/**/carcols.meta'
data_file 'VEHICLE_VARIATION_FILE' 'data/**/carvariations.meta'
data_file 'DLC_TEXT_FILE' 'dlctext.meta'

'''

audio_manifest = '''
fx_version 'adamant'

game 'gta5'

files {
	"audioconfig/*.dat151.rel",
	"audioconfig/*.dat54.rel",
	"audioconfig/*.dat10.rel",
	"audioconfig/*.dat10.rel.nametable",
	"audioconfig/*.dat151.rel.nametable",
	"audioconfig/*.dat54.rel.nametable",
	"sfx/**/*.awc"

}



'''

#Config!
#---------------------------------------------------------------------------------------------


City_Name = '' # if a carfolder doesn't already exist, this field must be filled in
resource_folder = Path(r'')#resources / or a folder with only cars in it
cars_folder = Path(r'') # path for car packs
Debug = False # adds debugging to 
Folder_Combine = True # turn this off, if all you want to do is combine audio files and or clean up your files
clean_up = True # deletes empty folders
singles = False # only does cars with one vehicle in the vehicle meta. if more than one it will be skipped and not added to the pack


#-------------------------------------------------------------------------------------------------


city_car_path = (Path(cars_folder) / (City_Name + '_CarPack')) # path for city made packs

#paths
vehicles_meta = 'vehicles.meta'
Path.mkdir(Path(cars_folder) / 'car_sounds', exist_ok='True',parents='True')
Path.mkdir(Path(cars_folder) / ('car_sounds' +'\\' 'audioconfig'),exist_ok='True', parents='True')
Path.mkdir(Path(cars_folder) / ('car_sounds' + '\\' + 'sfx'),exist_ok='True' , parents='True')
Path.mkdir(Path(city_car_path) / 'data', exist_ok='True',parents='True')
Path.mkdir(Path(city_car_path) / 'stream', exist_ok='True', parents='True')
server_data_folder = (Path(city_car_path) / 'data')
server_stream_folder = (Path(city_car_path) / 'stream')
fxmanifest_path = Path(Path(city_car_path) / 'fxmanifest.lua')
fxmanifest_path.write_text(fxmanifest)
audio_manifest_path = (Path(cars_folder) / 'car_sounds' )
audio_fxmanifest_path = Path(audio_manifest_path) / 'fxmanifest.lua'
audio_manifest_audioconfig_path = (Path(cars_folder) / ('car_sounds' + '\\' +'audioconfig'))
audio_manifest_sfx_path = (Path(cars_folder) / ('car_sounds' + '\\' + 'sfx'))
try:
    audio_fxmanifest_path.write_text(audio_manifest)
except:
    pass
#variables
spawn_meta = {}
spawns_re_obj = []
extra_txds = []
addies = []
pack_number = 0
pack_ext = '_' + str(pack_number)
addons_only_folders = []



if Debug == True:
    print(f'Debug mode is on! all debug files can be found at {Path(Path.home / 'carfile')} ')
    time.sleep(5)


#-------------------------------------------------------------------------------------------------
#

print('Please Wait.')
if Folder_Combine == True:
    for folder, subfolder, files in os.walk(resource_folder):
        
        
        ##Loops through to find sounds
        ##-------------------------------------------------------------------------------------------------
        if '.awc' in str(files):
            for f in files:
                sounds_dat = re.compile(fr'.*_sounds\.dat',re.IGNORECASE).search(f)
                awc_re_obj = re.compile(fr'.*(?=.awc)|(?=_npc.awc)').search(f)
                if awc_re_obj != None:
                    audio_manifest_sfx_path.mkdir(exist_ok='True',parents='True')
                    Path(Path(audio_manifest_sfx_path) / ('dlc_' + str(awc_re_obj.group()).split('_npc')[0])).mkdir(exist_ok='True',parents='True')
                    if Path(Path(audio_manifest_sfx_path)/ (('dlc_' + str(awc_re_obj.group()).split('_npc')[0]) + '\\' + str(f))).is_file  == False:
                        shutil.copy(Path(folder) / f , audio_manifest_sfx_path / ('dlc_' + str(awc_re_obj.group()).split('_npc')[0]))
                    else:
                        logging.debug(f'{f} already exists!')
                    if '_npc' in f:
                        if fr'data_file "AUDIO_WAVEPACK" "sfx/dlc_{str(f).strip('_npc.awc')}' not in Path(audio_fxmanifest_path).read_text():
                            with open(audio_fxmanifest_path, 'a', encoding='UTF-8') as fx_mani:
                                fx_mani.write(fr'data_file "AUDIO_WAVEPACK" "sfx/dlc_{str(f).split('_npc')[0]}"''\n')
        if '_sounds.dat' in str(files) or'_amp.dat' in str(files):
            for f in files:
                if '_game.dat' in f:
                    print(f)
                    game_dat = re.compile(fr'.*_game\.dat',re.IGNORECASE).search(f)
                    game_dat_stripped = re.compile(fr'.*(?=_game\.dat)').search(f)
                    #Path.mkdir(Path(audio_manifest_audioconfig_path) / str(game_dat_stripped.group()),exist_ok='True',parents='True')
                    if Path(audio_fxmanifest_path / f).is_file() == False:
                        shutil.copy(Path(folder) / f , Path(audio_manifest_audioconfig_path))
                    else:
                        logging.debug(f'{f} already exists')
                    
                    
                    if 'nametable' not in str(f):
                        if str(game_dat.group()) not in Path(audio_fxmanifest_path).read_text():
                            with open(audio_fxmanifest_path, 'a',encoding='UTF-8') as fx_mani:
                             fx_mani.write(f"data_file \'AUDIO_GAMEDATA\' \'audioconfig/{str(game_dat_stripped.group())}_game.dat\'\n")
        
                elif '_sounds.dat' in f:
                    print(f)
                    sounds_dat = re.compile(fr'.*_sounds\.dat',re.IGNORECASE).search(f)
                    sounds_dat_stripped = re.compile(fr'.*(?=_sounds\.dat)').search(f)
                    #Path.mkdir(Path(audio_manifest_audioconfig_path) / str(sounds_dat_stripped.group()),exist_ok='True',parents='True')
                    if Path(audio_fxmanifest_path / f).is_file() == False:
                        shutil.copy(Path(folder) / f , Path(audio_manifest_audioconfig_path))
                    else:
                        if Debug == True:
                            logging.debug(f'{f} already exists')
                    
                    if 'nametable' not in f:
                        if str(sounds_dat.group()) not in Path(audio_fxmanifest_path).read_text():
                            with open(audio_fxmanifest_path, 'a',encoding='UTF-8') as fx_mani:
                                fx_mani.write(f"data_file \'AUDIO_SOUNDDATA\' \'audioconfig/{str(sounds_dat.group())}\'\n")
                elif '_amp.dat' in f:
                    print(f)
                    amp_dat = re.compile(fr'.*_amp\.dat',re.IGNORECASE).search(f)
                    amp_dat_stripped = re.compile(fr'.*(?=_amp\.dat)').search(f)
                    #Path.mkdir(Path(audio_manifest_audioconfig_path) / str(amp_dat_stripped.group()),exist_ok='True',parents='True')
                    if Path(audio_fxmanifest_path / f).is_file() == False:
                        shutil.copy(Path(folder) / f , Path(audio_manifest_audioconfig_path))
                    else:
                        if Debug == True:
                            logging.debug(f'{f} already exists')

                    with open(audio_fxmanifest_path, 'a',encoding='UTF-8') as fx_mani:
                        if amp_dat.group() != fx_mani:
                            fx_mani.write(f"data_file \'AUDIO_SYNTHDATA\' \'audioconfig/{str(amp_dat.group())}\'\n")
                
#if vehicles.meta is found                
#-------------------------------------------------------------------------------------------------                
    
   
        if 'vehicles.meta' in str(files):
            with open(Path(Path(folder) / vehicles_meta ), 'r', encoding='UTF-8') as file:
                file = file.read()
                
            spawns_re_obj = re.compile(r'(?<=<modelName>).*(?=</modelName>)',re.IGNORECASE).findall(file)
            txd_re_obj = re.compile(r'(?<=<txdName>).*(?=</txdName>)', re.IGNORECASE).search(file)
            parent_txds = re.compile(r'<parent>.*?</child>',re.IGNORECASE | re.DOTALL).findall(file)
            anim_dict = re.compile(r'(?<=<animConvRoofDictName>).*(?=</animConvRoofDictName>)',re.IGNORECASE).search(file)
        else:
            pass
        
        
        
        
        
        
        
        #only occurs if one modelName is found
            
        if len(spawns_re_obj) == 1 and spawns_re_obj != None:
            Path.mkdir(server_stream_folder / spawns_re_obj[0],exist_ok='True',parents='True')
            spawn_meta.setdefault(spawns_re_obj[0], {'stream_path': str(server_stream_folder / spawns_re_obj[0])})
            if anim_dict != None:
                spawn_meta.get(spawns_re_obj[0]).setdefault('anim_dict',str(anim_dict.group()))
            
            if 'carcols.meta' in files:
                carcols_meta_read = (Path(folder) / 'carcols.meta').read_text()
                add_ons = re.compile(r'(?<=modelName>).*(?=</modelName>)').findall(carcols_meta_read)
                if len(add_ons) >= 1 :
                    spawn_meta.get(spawns_re_obj[0]).setdefault('add_ons', add_ons)

            for f in files:
                if '.meta' in f:
                    Path.mkdir(Path(Path(server_data_folder) / spawns_re_obj[0]), exist_ok='True',parents='True')
                    shutil.copy(Path(folder) / f, Path(server_data_folder) / spawns_re_obj[0])
                    
        #only occurs if two or more model names occur
                    
        elif len(spawns_re_obj) >= 2 and spawns_re_obj[0] != spawns_re_obj[1]:
            if singles == False:
                for spawn in spawns_re_obj:
                    if spawn not in spawn_meta:
                    
                        if 'data' not in subfolder and 'stream' in subfolder:
                            pack_path = Path(cars_folder / Path(str(folder).split('\\')[-1] + '_Pack'))
                            #pack_path.mkdir(exist_ok='True', parents='True')
                            pack_data = Path(Path(pack_path) / 'data')
                            #pack_data.mkdir(exist_ok='True',parents='True')
                        elif str(folder).split('\\')[-1].lower() == 'data':
                            pack_path = Path(cars_folder) / (str(Path(folder).parents[0]).split('\\')[-1] + '_Pack')
                            pack_data = Path(Path(pack_path) / 'data')
                        elif str(folder).split('\\')[-2].lower() == 'data':
                            if str(folder).split('\\')[-1] in spawns_re_obj:
                                pack_path = Path(Path(cars_folder) / (str(Path(folder).parents[1]).split('\\')[-1] + '_Pack'))
                                pack_data = Path(Path(pack_path) / ('data' + '\\' + str(folder).split('\\')[-1]))
                                #pack_data.mkdir(exist_ok='True',parents='True')
                            pack_path = (Path(cars_folder) / (str(Path(folder).parents[1]).split('\\')[-1] + '_Pack'))
                        else:
                            pack_path = (Path(cars_folder) / f'Car_Pack{pack_ext}')
                            pack_number += 1
                            pack_data =(Path(pack_path / f'data'))
                            pack_stream = Path(pack_path / ('stream' + '\\' + spawn))
                            

                        pack_stream = Path(Path(pack_path) / 'stream' / spawn)
                        spawn_meta.setdefault(spawn, {'pack_path': pack_path})
                        spawn_meta.get(spawn).setdefault('stream_path', pack_stream)
                        spawn_meta.get(spawn).setdefault('data_path', pack_data)
                        
                        if parent_txds != None:
                            for p in parent_txds:
                                child = re.compile(r'(?<=<child>).*?(?=</child>)').search(p)
                                parent = re.compile(r'(?<=<parent>).*?(?=</parent>)').search(p)
                                if child != None:
                                    if child.group() in spawn_meta.keys():

                                        if spawn_meta.get(child.group()):
                                            spawn_meta.get(child.group()).setdefault('extra_txds',[(parent.group() + '.ytd')])
                                            print(spawn_meta.get(child.group()).get('extra_txds'))
                                            if (parent.group() + '.ytd') not in spawn_meta.get(child.group()).get('extra_txds'):
                                                spawn_meta.get(child.group()).get('extra_txds').append(parent.group() + '.ytd')
                                                print(spawn_meta.get(child.group()).get('extra_txds'))
                            
                        #Path.mkdir(pack_stream,exist_ok='True',parents='True')
                        print(f'{spawn_meta.get(spawn).get('stream_path')}')
                        
                        if anim_dict != None or anim_dict != 'null':
                            spawn_meta.get(spawn).setdefault('anim_dict', anim_dict.group())
                        if 'carcols.meta' in str(files):
                            with open(Path(folder) / 'carcols.meta', 'r', encoding='UTF-8') as file:
                                file =  file.read()
                                
                                carcols_re_obj = re.compile(r'(?<=_).*(?=_modkit</kitName>)').findall(file)
                                if len(carcols_re_obj) == 1:
                                    model = re.compile(r'(?<=<modelName>).*(?=</modelName>)').findall(file)
                                    addies = model
                                    if carcols_re_obj[0] in spawn_meta.keys():
                                        spawn_meta.get(carcols_re_obj[0]).setdefault('add_ons',list(model))
                                elif len(carcols_re_obj) >= 2:
                                    kit_re_name = re.compile(r'<kitName>.*?(?=<kitName>)',re.IGNORECASE | re.DOTALL).findall(file)
                                    kit_re_name_last = re.compile(fr'{re.escape(carcols_re_obj[-1])}_modkit</kitName>.*?(?=</CVehicleModelInfoVarGlobal>)',re.IGNORECASE | re.DOTALL).search(file)
                                    if kit_re_name != None and len(kit_re_name) >=2:
                                        for kit in kit_re_name:
                                            kitName = re.compile(r'(?<=_).*(?=_modkit</kitName>)').search(kit)
                                            model = re.compile(r'(?<=<modelName>).*(?=</modelName>)').findall(kit)
                                            if model != None:
                                                if kitName.group() in spawn_meta.keys():
                                                    spawn_meta.get(kitName.group()).setdefault('add_ons',model)
                                                    
                                        if kit_re_name_last != None and kit_re_name_last.group():
                                            print(kit_re_name_last.group())
                                            kit = re.compile(r'.*(?=_modkit</kitName>)',re.IGNORECASE).search(kit_re_name_last.group())
                                            model = re.compile(r'(?<=<modelName>).*(?=</modelName>)').findall(kit_re_name_last.group())
                                            print(kit)
                                            if kit.group() != None and kit.group() in spawn_meta.keys():
                                                spawn_meta.get(kit.group()).setdefault('add_ons',model)

                                            
                                    
                        for f in files:
                            if '.meta' in f:
                                Path.mkdir(Path(spawn_meta.get(spawn).get('data_path')),exist_ok='True',parents='True')
                                shutil.copy(Path(folder) /  f , Path(spawn_meta.get(spawn).get('data_path')))
                            else:
                                pass
            else:
                pass
                    

            

        
        
        # script usually finds meta first. so this occurs if yft is found after meta // will cause an error if yft is found first
        #------------------------------------------------------------------------------------------------------------------------
        if '.yft' in str(files) or '.ycd' in str(files):
            for f in files:
                for v in spawn_meta:

                    
                    v_re = re.compile(fr'{re.escape(v)}(.ytd|.yft|_hi.yft|\+hi.ytd|\+hi.yft|_hi.ytd)',re.IGNORECASE).search(f)
                    
                    if v_re != None and str(v_re.group()).lower() == f.lower():
                        print(v_re.group())
                        Path.mkdir(Path(spawn_meta.get(v).get('stream_path')),exist_ok='True',parents='True')
                        if Path(Path(spawn_meta.get(v).get('stream_path')) / f).is_file() == False:
                            shutil.copy(Path(folder) / f, Path(spawn_meta.get(v).get('stream_path')))
                        else:
                            if Debug == True:
                                logging.debug(f'{f} already exists!')
                            else:
                                pass
                    
                    elif str(spawn_meta.get(v).get('anim_dict')).lower() + '.ycd' == f.lower():
                        Path.mkdir(Path(spawn_meta.get(v).get('stream_path')),exist_ok='True',parents='True')
                        if Path(Path(spawn_meta.get(v).get('stream_path')) / f).is_file() == False:
                            shutil.copy(Path(folder) / f, Path(spawn_meta.get(v).get('stream_path')))
                        else:
                            if Debug == True:
                                logging.debug(f'{f} already exists!')
                            else:
                                pass
                        
                        
                    elif spawn_meta.get(v).get('add_ons') != None:
                        for addons in spawn_meta.get(v).get('add_ons'):
                            if (str(addons) + '.yft') == f or (str(addons) + '.ytd') ==f:
                                Path(Path(spawn_meta.get(v).get('stream_path'))/ 'addons').mkdir(exist_ok='True',parents='True')
                                shutil.copy(Path(folder) / f,  Path(Path(spawn_meta.get(v).get('stream_path'))/ 'addons'))
                    elif spawn_meta.get(v).get('extra_txds') != None and f in spawn_meta.get(v).get('extra_txds'):
                        shutil.copy(Path(folder) / f, spawn_meta.get(v).get('stream_path'))
                        print(f)
                        
                        
                        
                        
                                
if clean_up == True:                    
    for folder,subfolder,files in os.walk(cars_folder):
        if str(folder).split('\\')[-1] == 'stream':
            if len(files) == 1 and '.ycd' in str(files):
                for f in files:
                    os.unlink(Path(folder) / f)
                        
        if len(subfolder) == 0 and len(files) == 0 and Path(folder).stat().st_size == 0:
            shutil.rmtree(folder)
            
        if len(subfolder) == 1 and 'addons' in subfolder and len(files) == 0:
            addons_only_folders += [folder]
        if '_Pack' in str(folder).split('\\')[-1]:
            if 'data' in subfolder and 'stream' in subfolder and not 'fxmanifest.lua' in files:
                Path(Path(folder) / 'fxmanifest.lua').write_text(fxmanifest)
        
            
    if len(addons_only_folders) != 0:
        print(f'do you want to delete {len(addons_only_folders)} folders only containing addons? ')

        
        while True:
            user_input = input('(Y)es | (N)o | (V)iew folders') 
            if 'y'.lower() in user_input.lower():
                for folder,subfolder,files in os.walk(cars_folder):
                    if len(subfolder) == 1 and 'addons' in subfolder and len(files) == 0:
                        shutil.rmtree(folder)
                print(f'\ndeleted {len(addons_only_folders)} Folders:')
                break
            elif 'n' in user_input.lower():
                break
            elif 'v' in user_input.lower():
                print(f'{'\n'.join(addons_only_folders)}')
print('finished')
