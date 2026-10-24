'use strict';
const RoleRadarRoleTools = {
  catalog: typeof module !== 'undefined' ? require('../role_catalog.json') : RoleRadarRoles,
  get(id) { return this.catalog.find(role=>role.id===id) || {label:'All supported roles',foundations:[]}; },
  name(id) { return this.get(id).label; },
};
if(typeof module !== 'undefined')module.exports=RoleRadarRoleTools;
