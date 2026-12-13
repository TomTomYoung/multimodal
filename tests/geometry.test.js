'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
global.window=global;
for (const file of ['project-data','geometry-adapter','narrative-geometry','prompt-core']) {
  require('node:vm').runInThisContext(require('node:fs').readFileSync(require.resolve('../'+file+'.js'),'utf8'));
}

const first=defaultProject.scenes[0];
test('俯瞰、あおり、真上、視線に平行な上方向',()=>{
  const cam=copyData(first.geometry.camera);
  assert.equal(classifyAngle(cam).composition[0],'high-angle shot');
  cam.eye.y=-2;
  assert.equal(classifyAngle(cam).composition[0],'low-angle shot');
  cam.eye={x:0,y:10,z:0};
  assert.equal(classifyAngle(cam).composition[0],'overhead shot');
  const center=projectToScreen(cam.target,cam);
  assert.equal(center.x,.5);
  assert.equal(center.y,.5);
  assert.ok(projectToScreen({x:1,y:0,z:0},cam).x>.5);
  cam.eye=cam.target;
  assert.equal(cameraFrame(cam),null);
});

test('カメラの向きと画角が画面位置と文章の両方に反映される',()=>{
  const scene=copyData(first);
  const cam=scene.geometry.camera, point=scene.geometry.objects[0].position;
  const before=projectToScreen(point,cam).x;
  assert.match(updatePromptFromScene(scene,defaultProject).rawPrompt,/Hero on the left.*Enemy on the right.*mask/);
  cam.eye.z*=-1;
  assert.ok(Math.abs(1-before-projectToScreen(point,cam).x)<1e-8);
  assert.match(updatePromptFromScene(scene,defaultProject).rawPrompt,/Hero on the right.*Enemy on the left/);
  cam.fovDeg=90;
  assert.ok(projectToScreen(point,cam).x<1-before);
  cam.projection='orthographic';
  const x=projectToScreen(point,cam).x;
  cam.fovDeg=10;
  assert.equal(x,projectToScreen(point,cam).x);
});

test('カメラの背後の人を除外し、場面別に環境を切り替える',()=>{
  const scene=copyData(first);
  scene.geometry.objects[0].position.z=30;
  assert.equal(analyzeScene(scene.geometry).actors[0].visible,false);
  assert.doesNotMatch(updatePromptFromScene(scene,defaultProject).rawPrompt,/Hero|blue hair|two-shot/);
  const morning=updatePromptFromScene(defaultProject.scenes[2],defaultProject);
  assert.match(morning.rawPrompt,/sunrise/);
  assert.doesNotMatch(morning.rawPrompt,/night/);
});

test('カメラID・補助線メタデータ・小物・追加属性を変換で失わない',()=>{
  const g=copyData(defaultProject.scenes[1].geometry);
  g.objects.push({...g.objects[0],id:'item',type:'prop',userField:'abc'});
  g.extraInfo={x:1};
  const converted=geometryToCanvasState(g);
  assert.deepEqual(canvasStateToGeometry(converted),g);
  converted.camera.eye.x=10;
  converted.entities[0].meta.position.x=17;
  assert.notEqual(g.objects[0].position.x,17);
  assert.notEqual(g.camera.eye.x,10);
});

test('群衆プリセットは毎回同じ10人を別の位置に置く',()=>{
  const scene={...defaultProject.scenes[2],focusNodeId:'ev-7'};
  const g=updateGeometryFromNarrative(scene,defaultProject);
  assert.deepEqual(g,updateGeometryFromNarrative(scene,defaultProject));
  assert.equal(new Set(g.objects.map(o=>JSON.stringify(o.position))).size,10);
  assert.equal(analyzeScene(g).actors.filter(a=>a.visible).length,10);
});
