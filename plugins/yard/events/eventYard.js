module.exports = {
  id: "EVENT_YARD_ARCADE",
  name: "Play Backyard Kingdom",
  groups: ["EVENT_GROUP_SCENE"],
  fields: [{key:"rounds", label:"Stages per game", type:"number", min:1, max:8, defaultValue:8}],
  compile(input, {appendRaw}) {
    appendRaw(".globl b_yard_arcade, _yard_arcade");
    appendRaw("VM_PUSH_CONST " + Math.max(1, Math.min(8, Number(input.rounds) || 8)));
    appendRaw("VM_CALL_NATIVE b_yard_arcade, _yard_arcade");
    appendRaw("VM_POP 1");
  }
};
