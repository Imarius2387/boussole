'use strict';

const test=require('node:test');
const assert=require('node:assert/strict');
const {migrateV1State}=require('../scripts/preview-v1-to-v2');

test('migrates intent and separates planned from actual time',()=>{
  const state={
    goals:[{id:'g1',text:'Validate objective',horizon:'long',pillar:'professionnel',status:'todo'}],
    projects:[{id:'p1',name:'Project A',status:'doing',links:'https://github.com/example/repo https://chatgpt.com/g/g-test'}],
    tasks:[{id:'t1',text:'Do work',status:'todo',projectId:'p1',durationMinutes:60,urgency:'week'}],
    recurring:[{id:'r1',text:'Train',pillarId:'personnel',subcat:'sport',durationMinutes:45,frequency:{count:3,unit:'week'}}],
    knownLocations:[{id:'l1',name:'Gym',lat:45,lng:2,pillarId:'personnel',visitCount:8}],
    blocks:[
      {id:'b_geo_1',title:'Gym',date:'2026-12-20',startHour:18,startMinute:0,durationMinutes:60,pillarId:'personnel'},
      {id:'b_plan_1',title:'Study',date:'2026-12-20',startHour:20,startMinute:0,durationMinutes:90,pillarId:'professionnel'}
    ]
  };
  const out=migrateV1State(state);
  assert.equal(out.goals.length,1);
  assert.equal(out.projects.length,1);
  assert.equal(out.tasks.length,1);
  assert.equal(out.routines.length,1);
  assert.equal(out.locations.length,1);
  assert.equal(out.timeSegments.length,1);
  assert.equal(out.calendarEvents.length,1);
  assert.equal(out.timeSegmentAreaLinks.length,1);
  assert.equal(out.projectWorkspaces.length,2);
  assert.ok(out.warnings.some(w=>w.includes('project→goal')));
});

test('does not duplicate one actual interval across contextual areas',()=>{
  const state={
    blocks:[{id:'b_geo_x',title:'Mixed context',date:'2026-12-20',startHour:10,durationMinutes:120,pillarId:'familial'}]
  };
  const out=migrateV1State(state);
  assert.equal(out.timeSegments.length,1);
  assert.equal(out.timeSegmentAreaLinks.length,1);
  assert.equal(out.timeSegmentAreaLinks[0].allocation_weight,1);
});
