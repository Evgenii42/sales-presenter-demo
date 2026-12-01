const fs=require('node:fs');
module.exports=()=>{
 if(process.env.PLAYWRIGHT_CHROME_EXECUTABLE)return {headless:true,executablePath:process.env.PLAYWRIGHT_CHROME_EXECUTABLE};
 if(process.env.BROWSER_CHANNEL)return {headless:true,channel:process.env.BROWSER_CHANNEL};
 if(process.platform==='win32')for(const executablePath of ['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'])if(fs.existsSync(executablePath))return {headless:true,executablePath};
 return {headless:true};
};
