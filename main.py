import os, shutil
win=os.name=="nt"
import time, subprocess, datetime, math
from pathlib import Path

names = ['Air Draw','Object Detection','LED Brightness','Drowsiness Alarm','Jarvis','Face Detection','Vehicle Counter']
def port():
    from serial.tools.list_ports import comports
    for p in comports():
        print(p.device, p.description)
    s=input('Uno port (Enter for simulation): ').strip()
    if not win:
        if s and s not in [p.device for p in comports()]: raise ValueError('Select a listed port')
        return s
    s=s.upper()
    if s and not (s.startswith('COM') and s[3:].isdigit()):
        raise ValueError('Expected a port such as COM4')
    return s

def upload():
    p=port()
    if p and input('Replaces the sketch on '+p+'. Type UNO to flash an Uno R3: ')=='UNO':
        root=Path('upload/avrdude_Windows_32bit' if win else 'upload')
        subprocess.run([str(root/('bin/avrdude.exe' if win else 'bin/avrdude')),'-C',str(root/'etc/avrdude.conf'),'-p','atmega328p','-c','arduino','-P',p,'-b','115200','-D','-U','flash:w:Uno.hex:i'],check=True)
        print('Verified. Select 3 or 4.')

def jarvis():
    if win: import sounddevice as sd
    else: from audio_linux import record
    from pocketsphinx import Decoder
    commands=['hello','what time is it','what is the date','open calculator','open notepad','show drawings','flip a coin','roll dice','stop']
    print('Commands:', *commands, sep='\n')
    dec=Decoder(lm=None,loglevel='ERROR')
    dec.add_jsgf_string('voice','#JSGF V1.0; grammar voice; public <command> = [jarvis] ('+' | '.join(commands)+');')
    dec.activate_search('voice')
    while True:
        cmd=input('Enter to speak for 3 seconds, or type a command: ').strip().lower()
        if not cmd:
            print('Listening...')
            samples=sd.rec(48000,samplerate=16000,channels=1,dtype='int16',blocking=True).tobytes() if win else record()
            dec.start_utt()
            dec.process_raw(samples,False,True)
            dec.end_utt()
            cmd=dec.hyp().hypstr if dec.hyp() else ''
        cmd=cmd.removeprefix('jarvis ')
        print('Heard:',cmd)
        if cmd=='stop': return
        import random, os
        now=datetime.datetime.now()
        reply={'hello':'Hello, I am Jarvis','what time is it':now.strftime('%I:%M %p'),
               'what is the date':now.strftime('%A %B %d %Y'),'flip a coin':random.choice(['heads','tails']),
               'roll dice':str(random.randint(1,6))}.get(cmd,'Please try again')
        if cmd in ('open calculator','open notepad'):
            app=(('calc.exe' if win else 'gnome-calculator') if cmd.endswith('calculator') else ('notepad.exe' if win else 'gnome-text-editor'))
            if not shutil.which(app):
                print('Missing application',app)
                continue
            subprocess.Popen([app])
            reply='Opening '+cmd.split()[-1]
        if cmd=='show drawings':
            os.startfile(str(Path('output').resolve())) if win else subprocess.Popen(['xdg-open','output'])
            reply='Opening drawings'
        print(reply)
        if not win:
            if shutil.which('spd-say'): subprocess.run(['spd-say',reply])
            continue
        subprocess.run(['powershell.exe','-NoProfile','-Command',"$speaker=New-Object -ComObject SAPI.SpVoice; $speaker.Speak('"+reply+"') | Out-Null"])

if __name__=='__main__':
    Path('output').mkdir(exist_ok=True)
    while True:
        print('\nSEVEN   /   OFFLINE LAB')
        for i,n in enumerate(names,1): print(i,n)
        print('8 Upload Uno firmware\n9 Test circuit\n0 Exit')
        choice=input('Choose: ').strip()
        try:
            if choice=='0': break
            if choice=='9':
                import serial
                device=port()
                test=input('L for LED sweep or B for brief buzzer test: ').upper()
                if device and test in ('L','B'):
                    with serial.Serial(device,115200,timeout=.5) as board:
                        time.sleep(2)
                        board.reset_input_buffer()
                        for level in ([0,32,128,255,0] if test=='L' else [256,0]):
                            board.write(f'{level}\n'.encode())
                            if board.readline().strip()!=str(level).encode():
                                raise RuntimeError('No acknowledgement. Upload firmware first.')
                            print('Confirmed',level)
                            time.sleep(.45)
            elif choice=='8': upload()
            elif choice=='5': jarvis()
            elif choice in list('123467'):
                from vision import run
                run(int(choice),names[int(choice)-1],port() if choice in ('3','4') else '')
        except Exception:
            import traceback
            traceback.print_exc()
            print('See README.md for troubleshooting.')
