using System;
using System.Collections.Generic;
using System.Linq;
using PocketMiner.Editor;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using VRC.SDK3.Avatars.Components;
using VRC.SDKBase;
using Object = UnityEngine.Object;

// Runs the generated Unity Animator graph. The SDK editor does not implement
// the client's avatar parameter driver, so this fixture applies its serialized
// Set entries once, exactly when the corresponding Animator state is entered.
public static class TabletGrabGraphCheck
{
    sealed class Probe
    {
        public readonly Animator animator;
        readonly Dictionary<int,AnimatorState> states;
        readonly Dictionary<string,AnimatorControllerParameterType> types;
        int previous;
        public Probe(Animator animator, AnimatorController controller)
        {
            this.animator=animator;
            states=controller.layers[0].stateMachine.states.ToDictionary(
                s=>Animator.StringToHash(s.state.name),s=>s.state);
            types=controller.parameters.ToDictionary(p=>p.name,p=>p.type);
        }
        public string State => states[animator.GetCurrentAnimatorStateInfo(0).shortNameHash].name;
        public void Set(string name,float value)
        {
            switch (types[name])
            {
                case AnimatorControllerParameterType.Bool: animator.SetBool(name,value!=0); break;
                case AnimatorControllerParameterType.Int: animator.SetInteger(name,(int)value); break;
                case AnimatorControllerParameterType.Float: animator.SetFloat(name,value); break;
                default: throw new InvalidOperationException(name);
            }
        }
        public void Tick(int count=30)
        {
            for(int i=0;i<count;i++)
            {
                animator.Update(1f/60f);
                int hash=animator.GetCurrentAnimatorStateInfo(0).shortNameHash;
                if (hash==0 || hash==previous) continue;
                previous=hash;
                foreach(var driver in states[hash].behaviours.OfType<VRCAvatarParameterDriver>())
                {
                    if(driver.localOnly && !animator.GetBool("IsLocal")) continue;
                    foreach(var change in driver.parameters)
                    {
                        if(change.type!=VRC_AvatarParameterDriver.ChangeType.Set)
                            throw new InvalidOperationException("Unsupported driver in placement graph " + State);
                        Set(change.name,change.value);
                    }
                }
            }
        }
        public void Expect(int mode,string context)
        {
            int actual=animator.GetInteger("TabletAttach");
            if(actual!=mode)throw new InvalidOperationException(context+": expected TabletAttach="+mode+
                ", got "+actual+" ("+State+")");
        }
        public void Menu(int command,int mode)
        {
            Set("PM_TabletPlace",command);
            Tick();
            Expect(mode,"Menu command "+command);
            Set("PM_TabletPlace",0);
            Tick(3);
        }
    }
    public static void Run()
    {
        foreach (bool quest in new[]{false,true})
        {
            var source=AssetDatabase.LoadAssetAtPath<AnimatorController>(quest?
                PocketMinerGenerator.QuestControllerPath:PocketMinerGenerator.ControllerPath);
            var verify=AnimatorController.CreateAnimatorControllerAtPath(AssetDatabase.GenerateUniqueAssetPath(
                "Assets/Editor/TabletGrabGraph"+(quest?"Q":"PC")+".controller"));
            verify.parameters=source.parameters;
            verify.layers=new[]{source.layers.Single(l=>l.name=="PM_TabletGrab")};
            var go=new GameObject("TabletGrabGraph");
            try
            {
                var a=go.AddComponent<Animator>();
                a.runtimeAnimatorController=verify;a.cullingMode=AnimatorCullingMode.AlwaysAnimate;
                var p=new Probe(a,verify);
                p.Set("IsLocal",1);p.Set("VRMode",1);p.Set("TabletShow",0);p.Tick();
                p.Set("TabletShow",1);p.Tick(100);
                p.Expect(3,"Newly drawn tablet should be stationary");
                foreach(var side in new[]{"L","R"})
                {
                    string hand="Gesture"+(side=="L"?"Left":"Right");
                    string near="PM_GrabNear"+side;
                    int held=side=="L"?5:6;
                    p.Set(near,0);p.Set(hand,1);p.Tick();p.Expect(3,"Distant fist "+side);
                    p.Set(hand,2);p.Set(near,1);p.Tick();p.Expect(3,"Open hand near grip "+side);
                    p.Set(hand,1);p.Tick();p.Expect(held,"Close hand on grip "+side);
                    p.Set(near,0);p.Tick();p.Expect(held,"Grip after leaving contact volume "+side);
                    p.Set(hand,2);p.Tick();p.Expect(3,"Release grip "+side);
                }
                p.Set("VRMode",0);p.Set("GestureLeft",1);p.Set("PM_GrabNearL",1);p.Tick();
                p.Expect(3,"Desktop gestures should not grab tablet");
                p.Set("PM_GrabNearL",0);p.Set("GestureLeft",0);
                p.Menu(1,0);p.Menu(2,1);p.Menu(3,2);p.Menu(4,3);p.Menu(5,4);p.Menu(4,3);
                p.Set("IsLocal",0);p.Set("VRMode",1);
                p.Set("PM_GrabNearL",1);p.Set("GestureLeft",1);p.Set("PM_TabletPlace",1);p.Tick(100);
                p.Expect(3,"Remote avatar accepted local hand/menu");
                p.Set("PM_TabletPlace",0);p.Set("IsLocal",1);p.Set("TabletShow",0);p.Tick();
                int hiddenMode=a.GetInteger("TabletAttach");
                p.Set("GestureLeft",2);p.Tick();p.Set("GestureLeft",1);p.Tick();
                p.Expect(hiddenMode,"Hidden tablet accepted a nearby hand");
                p.Set("PM_GrabNearL",0);p.Set("GestureLeft",0);p.Set("TabletShow",1);p.Tick(100);
                p.Expect(3,"Draw after hide");
                Debug.Log("GRAB_GRAPH_PASS quest="+quest+" left=true right=true menu=true hidden=true remote=true");
            }
            finally {Object.DestroyImmediate(go);}
        }
    }
}
