#!/usr/bin/env node
'use strict';

const fs = require('fs');

const BASE_AREAS = [
  { id:'area:familial', slug:'familial', name:'Familial', kind:'DOMAIN', parent_id:null },
  { id:'area:social', slug:'social', name:'Social', kind:'DOMAIN', parent_id:null },
  { id:'area:professionnel', slug:'professionnel', name:'Professionnel', kind:'DOMAIN', parent_id:null },
  { id:'area:personnel', slug:'personnel', name:'Personnel', kind:'DOMAIN', parent_id:null },

  { id:'area:personnel:sante', slug:'personnel/sante', name:'Santé', kind:'SUBDOMAIN', parent_id:'area:personnel' },
  { id:'area:personnel:sport', slug:'personnel/sport', name:'Sport', kind:'HEALTH_PILLAR', parent_id:'area:personnel:sante' },
  { id:'area:personnel:alimentation', slug:'personnel/alimentation', name:'Alimentation', kind:'HEALTH_PILLAR', parent_id:'area:personnel:sante' },
  { id:'area:personnel:sommeil', slug:'personnel/sommeil', name:'Sommeil', kind:'HEALTH_PILLAR', parent_id:'area:personnel:sante' },
  { id:'area:personnel:medical', slug:'personnel/medical', name:'Suivi médical', kind:'HEALTH_PILLAR', parent_id:'area:personnel:sante' }
];

function asArray(v){ return Array.isArray(v) ? v : []; }
function str(v){ return v == null ? '' : String(v); }

function stableLegacyId(prefix, value, index){
  const raw = str(value).trim();
  return prefix + ':' + (raw || ('row-' + index));
}

function slugify(v){
  return str(v)
    .normalize('NFD').replace(/[\u0300-\u036f]/g,'')
    .toLowerCase().trim()
    .replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'') || 'unknown';
}

function extractUrls(value){
  const text = str(value);
  const matches = text.match(/https?:\/\/[^\s,;]+/g) || [];
  return Array.from(new Set(matches.map(x => x.replace(/[)\].]+$/,''))));
}

function toIsoFromBlock(block){
  if(!block || !block.date) return {start_at:null,end_at:null};
  const parts = str(block.date).split('-').map(Number);
  if(parts.length !== 3 || parts.some(Number.isNaN)) return {start_at:null,end_at:null};
  const h = Number(block.startHour || 0);
  const m = Number(block.startMinute || 0);
  const durationMinutes = Number(
    block.durationMinutes != null ? block.durationMinutes :
    block.durationHours != null ? block.durationHours * 60 : 0
  );
  const start = new Date(parts[0], parts[1]-1, parts[2], h, m, 0, 0);
  const end = new Date(start.getTime() + Math.max(0,durationMinutes)*60000);
  return {
    start_at: Number.isNaN(start.getTime()) ? null : start.toISOString(),
    end_at: Number.isNaN(end.getTime()) ? null : end.toISOString()
  };
}

function migrateV1State(state){
  state = state || {};
  const out = {
    schemaVersion:'kairo-v2-preview-1',
    generatedAt:new Date().toISOString(),
    lifeAreas:BASE_AREAS.map(x=>({...x})),
    goals:[],
    goalAreaLinks:[],
    projects:[],
    projectGoalLinks:[],
    milestones:[],
    projectWorkspaces:[],
    tasks:[],
    routines:[],
    calendarEvents:[],
    locations:[],
    timeSegments:[],
    timeSegmentAreaLinks:[],
    warnings:[],
    unmapped:{}
  };

  const areaByLegacy = new Map([
    ['familial','area:familial'],
    ['social','area:social'],
    ['professionnel','area:professionnel'],
    ['personnel','area:personnel'],
    ['personnel/sante','area:personnel:sante'],
    ['personnel/sport','area:personnel:sport'],
    ['personnel/alimentation','area:personnel:alimentation'],
    ['personnel/sommeil','area:personnel:sommeil'],
    ['personnel/medical','area:personnel:medical']
  ]);

  function ensureArea(pillar, subcat){
    if(!pillar && !subcat) return null;
    const p = slugify(pillar);
    const s = subcat ? slugify(subcat) : '';
    const composite = s ? p + '/' + s : p;

    // Known health aliases.
    const aliases = {
      'personnel/sante':'personnel/sante',
      'personnel/sport':'personnel/sport',
      'personnel/alimentation':'personnel/alimentation',
      'personnel/sommeil':'personnel/sommeil',
      'personnel/suivi-medical':'personnel/medical',
      'personnel/medical':'personnel/medical'
    };
    const canonical = aliases[composite] || composite;
    if(areaByLegacy.has(canonical)) return areaByLegacy.get(canonical);
    if(areaByLegacy.has(p) && !s) return areaByLegacy.get(p);

    const parentId = areaByLegacy.get(p) || null;
    if(!areaByLegacy.has(canonical)){
      const id='area:legacy:'+canonical;
      out.lifeAreas.push({
        id,
        slug:canonical,
        name:subcat || pillar || canonical,
        kind:'CUSTOM',
        parent_id:parentId,
        legacy:true
      });
      areaByLegacy.set(canonical,id);
      out.warnings.push('Created custom life area from legacy classification: '+canonical);
    }
    return areaByLegacy.get(canonical);
  }

  asArray(state.goals).forEach((g,i)=>{
    const id=stableLegacyId('goal',g.id,i);
    out.goals.push({
      id,
      legacy_source_id:g.id || null,
      parent_goal_id:g.parentGoalId ? 'goal:'+g.parentGoalId : null,
      title:g.text || g.title || 'Untitled goal',
      description:g.notes || '',
      horizon:(g.horizon || 'moyen').toUpperCase(),
      status:(g.status || 'todo').toUpperCase(),
      explicit_priority:g.priority == null ? null : Number(g.priority),
      target_date:g.deadline || null,
      desired_outcome:g.outcome || null,
      success_criteria:g.successCriteria || null,
      created_at:g.createdAt || null
    });
    const areaId=ensureArea(g.pillar,g.subcat);
    if(areaId) out.goalAreaLinks.push({goal_id:id,area_id:areaId,is_primary:true,contribution_weight:null});
  });

  asArray(state.projects).forEach((p,i)=>{
    const id=stableLegacyId('project',p.id,i);
    out.projects.push({
      id,
      legacy_source_id:p.id || null,
      name:p.name || p.text || 'Untitled project',
      description:p.notes || '',
      status:(p.status || 'todo').toUpperCase(),
      portfolio_priority:p.priority == null ? null : Number(p.priority),
      maturity:p.maturity || null,
      dominant_objective:p.objective || null,
      intended_weekly_minutes:p.intendedWeeklyMinutes == null ? null : Number(p.intendedWeeklyMinutes),
      created_at:p.createdAt || null
    });

    extractUrls(p.links).forEach((url,j)=>{
      let type='OTHER';
      if(/chatgpt\.com/i.test(url)) type='CHATGPT';
      else if(/claude\.ai/i.test(url)) type='CLAUDE';
      else if(/github\.com/i.test(url)) type='GITHUB';
      else if(/drive\.google\.com|docs\.google\.com/i.test(url)) type='DRIVE';
      out.projectWorkspaces.push({
        id:id+':workspace:'+j,
        project_id:id,
        workspace_type:type,
        label:null,
        url,
        role:null,
        is_primary:j===0
      });
    });

    if(p.goalId){
      out.projectGoalLinks.push({project_id:id,goal_id:'goal:'+p.goalId,is_primary:true,contribution_weight:null});
    }
  });

  asArray(state.tasks).forEach((t,i)=>{
    out.tasks.push({
      id:stableLegacyId('task',t.id,i),
      legacy_source_id:t.id || null,
      title:t.text || t.title || 'Untitled task',
      status:(t.status || 'todo').toUpperCase(),
      project_id:t.projectId ? 'project:'+t.projectId : null,
      milestone_id:t.milestoneId ? 'milestone:'+t.milestoneId : null,
      goal_id:t.goalId ? 'goal:'+t.goalId : null,
      due_at:t.deadline || null,
      earliest_at:t.earliestAt || null,
      estimated_minutes:t.durationMinutes == null ? null : Number(t.durationMinutes),
      urgency:t.urgency || null,
      importance:t.importance == null ? null : t.importance,
      energy_requirement:t.energyRequirement || null,
      context_requirements:t.context || null,
      priority_override:t.priority == null ? null : Number(t.priority),
      source:'LEGACY_V1',
      created_at:t.createdAt || null,
      completed_at:t.doneAt || null
    });
  });

  asArray(state.recurring).forEach((r,i)=>{
    out.routines.push({
      id:stableLegacyId('routine',r.id,i),
      legacy_source_id:r.id || null,
      title:r.text || r.title || 'Untitled routine',
      linked_goal_id:r.goalId ? 'goal:'+r.goalId : null,
      linked_project_id:r.projectId ? 'project:'+r.projectId : null,
      area_id:ensureArea(r.pillarId || r.pillar,r.subcat),
      recurrence_rule:r.frequency || {count:1,unit:'day'},
      expected_minutes:r.durationMinutes == null ? null : Number(r.durationMinutes),
      preferred_time_window:r.timeFixed || null,
      anchor_event:r.anchorEvent || null,
      active:r.active !== false
    });
  });

  asArray(state.knownLocations).forEach((loc,i)=>{
    out.locations.push({
      id:stableLegacyId('location',loc.id,i),
      legacy_source_id:loc.id || null,
      name:loc.name || 'Unnamed location',
      latitude:Number(loc.lat),
      longitude:Number(loc.lng),
      radius_m:Number(loc.radiusM || 500),
      default_area_id:ensureArea(loc.pillarId || loc.pillar,loc.subcat),
      visit_count:Number(loc.visitCount || 0),
      trusted:Number(loc.visitCount || 0) >= 5
    });
  });

  asArray(state.blocks).forEach((b,i)=>{
    const times=toIsoFromBlock(b);
    const isGeo=str(b.id).startsWith('b_geo_') || b.source === 'gps' || b.isGeo === true;
    const areaId=ensureArea(b.pillarId || b.pillar,b.subcat);
    if(isGeo){
      const id=stableLegacyId('segment',b.id,i);
      out.timeSegments.push({
        id,
        legacy_source_id:b.id || null,
        start_at:times.start_at,
        end_at:times.end_at,
        status:'CONFIRMED',
        source_summary:'LEGACY_GPS_BLOCK',
        confidence:1,
        primary_area_id:areaId,
        project_id:b.projectId ? 'project:'+b.projectId : null,
        goal_id:b.goalId ? 'goal:'+b.goalId : null,
        location_id:b.locationId ? 'location:'+b.locationId : null,
        activity_label:b.title || null,
        notes:b.notes || ''
      });
      if(areaId) out.timeSegmentAreaLinks.push({time_segment_id:id,area_id:areaId,role:'PRIMARY',allocation_weight:1});
    } else {
      out.calendarEvents.push({
        id:stableLegacyId('event',b.id,i),
        legacy_source_id:b.id || null,
        title:b.title || 'Untitled event',
        start_at:times.start_at,
        end_at:times.end_at,
        source:'LEGACY_BLOCK',
        task_id:b.taskId ? 'task:'+b.taskId : null,
        project_id:b.projectId ? 'project:'+b.projectId : null,
        goal_id:b.goalId ? 'goal:'+b.goalId : null,
        location_id:b.locationId ? 'location:'+b.locationId : null,
        fixed:Boolean(b.fixed),
        notes:b.notes || ''
      });
    }
  });

  // Preserve modules intentionally deferred from core migration.
  for(const key of ['medical','foodLog','activityLog','sleepQualityLog','healthScores','journal','finance','weekNotes','weekProfiles','weekTypeAssignments']){
    if(state[key] != null) out.unmapped[key]=state[key];
  }

  if(out.projectGoalLinks.length === 0 && out.projects.length && out.goals.length){
    out.warnings.push('No explicit project→goal links found in v1. Do not infer them silently; require later linking.');
  }

  return out;
}

if(require.main === module){
  const file=process.argv[2];
  if(!file){
    console.error('Usage: node scripts/preview-v1-to-v2.js <v1-state.json>');
    process.exit(1);
  }
  const state=JSON.parse(fs.readFileSync(file,'utf8'));
  process.stdout.write(JSON.stringify(migrateV1State(state),null,2));
}

module.exports={migrateV1State,toIsoFromBlock,extractUrls};
