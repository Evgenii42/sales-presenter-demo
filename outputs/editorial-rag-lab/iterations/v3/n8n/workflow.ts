import {languageModel,newCredential,node,trigger,workflow} from '@n8n/workflow-sdk';
const start=trigger({type:'n8n-nodes-base.manualTrigger',version:1,config:{name:'Manual editorial test'}});
const model=languageModel({type:'@n8n/n8n-nodes-langchain.lmChatGoogleGemini',version:1.1,
config:{name:'Gemini 3.8 Flash',parameters:{modelName:'models/gemini-3.8-flash',options:{maxOutputTokens:12000}},
credentials:{googlePalmApi:newCredential('Google Gemini(PaLM) Api account 2')}}});
const write=node({type:'@n8n/n8n-nodes-langchain.chainLlm',version:1.9,
config:{name:'Editorial batch',parameters:{promptType:'define',text:'Ответь одним словом: готово'},subnodes:{model}}});
export default workflow('samolet-editorial-rag-v3','Самолет | редакторская лаборатория v3 | ручной тест').add(start).to(write);
