"""sprites.py <race 0-5>: saves the picture memory of moving things (and colours) of a race, at the start and after every mid-race load."""
import sys,subprocess
D='./';c=int(sys.argv[1]);tag=sys.argv[2] if len(sys.argv)>2 else 'old';out=D+f'work/mm/r/spr-{tag}-{c}'
lua='''local c=%d local R=emu.memType.nesInternalRam local V=emu.memType.nesPpuMemory
local sch={{300,306,"start"},{550,554,"a"},{580,580,"up"},{603,603,"left"},{630,635,"a"},{680,685,"a"}} local f=0
emu.addEventCallback(function() local s={a=false,b=false,start=false,select=false,up=false,down=false,left=false,right=false} for _,x in ipairs(sch) do if f+1>=x[1] and f+1<=x[2] then s[x[3]]=true end end emu.setInput(s,0) end,emu.eventType.inputPolled)
emu.addEventCallback(function() f=f+1
 if f>=681 and f<=683 then emu.write(0x34,c,R) emu.write(0x8D,1,R) end
 if f==1000 then local h=io.open("%s.bin","wb") local t={} for a=0x1000,0x1FFF do t[#t+1]=string.char(emu.read(a,V)) end for a=0x3F00,0x3F1F do t[#t+1]=string.char(emu.read(a,V)) end h:write(table.concat(t)) h:close() os.exit(0) end
end,emu.eventType.endFrame)'''%(c,out)
open(out+'.lua','w').write(lua);w=lambda s:s.replace('/','\\')
subprocess.run([w(D+'tools/mesen-test/Mesen.exe'),'--testRunner',w(out+'.lua'),w(D+'build/mod/MiladyMadness.nes')],capture_output=True,timeout=50)
