/* Publishing now leaves an explicit receipt for the user to acknowledge. */
exports.finish=async page=>{
  const dialog=page.locator('.editor-publication-dialog');
  await dialog.getByRole('button',{name:'Готово',exact:true}).click();
  await dialog.waitFor({state:'detached'});
};
