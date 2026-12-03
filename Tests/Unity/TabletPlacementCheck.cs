using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using nadena.dev.ndmf;
using PocketMiner.Editor;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using VRC.SDK3.Avatars.Components;
using VRC.SDK3.Dynamics.Constraint.Components;
using VRC.SDK3.Dynamics.Contact.Components;
using Object = UnityEngine.Object;

// Editor-only integration probe for the isolated SDK test project.
[InitializeOnLoad]
public static class TabletPlacementCheck
{
    const string Flag = "PocketMiner.TabletPlacement43.Active";
    const string Sample = "Packages/com.vrchat.avatars/Samples/Dynamics/Robot Avatar/Avatar Dynamics Robot Avatar PC.unity";
    static IEnumerator steps;
    static double deadline;
    static int nextFrame;

    static TabletPlacementCheck() { EditorApplication.update += Update; }
    static void Require(bool ok, string reason)
    {
        if (!ok) throw new InvalidOperationException(reason);
    }

    public static void Run()
    {
        try
        {
            EditorSceneManager.OpenScene(Sample);
            var sample = Object.FindObjectsOfType<VRCAvatarDescriptor>(true)
                .First(a => a.GetComponent<Animator>()?.isHuman == true);
            foreach (bool quest in new[] { false, true })
            {
                string suffix = quest ? "Quest" : "PC";
                var source = Object.Instantiate(sample.gameObject);
                source.name = "TabletSource" + suffix;
                var desc = source.GetComponent<VRCAvatarDescriptor>();
                desc.customExpressions = false;
                desc.expressionParameters = null;
                desc.expressionsMenu = null;
                desc.customizeAnimationLayers = false;
                Require(PocketMinerAvatarSetup.InstallToAvatar(source, quest), "Install failed " + suffix);
                var fx = AssetDatabase.LoadAssetAtPath<AnimatorController>(quest
                    ? PocketMinerGenerator.QuestControllerPath : PocketMinerGenerator.ControllerPath);
                var controller = AnimatorController.CreateAnimatorControllerAtPath(AssetDatabase.GenerateUniqueAssetPath(
                    "Assets/Editor/TabletPlacement" + suffix + ".controller"));
                controller.parameters = fx.parameters;
                controller.layers = fx.layers.Where(l => l.name == "PM_Tablet" || l.name == "PM_TabletTouchRouter").ToArray();
                Require(controller.layers.Length == 2, "Placement/touch layer not found");
                var baked = AvatarProcessor.ManualProcessAvatar(source);
                baked.name = "TabletProbe" + suffix;
                baked.transform.position += Vector3.right * (quest ? 9f : 3f);
                Object.DestroyImmediate(source);
                var rig = baked.GetComponentsInChildren<VRCParentConstraint>(true).Single(c => c.name == "TabletRig");
                var human = baked.GetComponent<Animator>();
                var bones = new[] {HumanBodyBones.LeftHand, HumanBodyBones.RightHand, HumanBodyBones.Hips, HumanBodyBones.Head};
                Require(rig.Sources.Count == bones.Length, "Four tablet anchors expected " + suffix);
                for (int i = 0; i < bones.Length; i++)
                    Require(rig.Sources[i].SourceTransform.IsChildOf(human.GetBoneTransform(bones[i])),
                        "MA attachment absent at " + bones[i]);
                Require(rig.transform.Find("GripAdjust/Tablet") != null, "Missing tablet on world-space rig");
                Require(baked.GetComponentsInChildren<MeshFilter>(true).Count(r => r.name == "Tab_MoneyMant") == 1,
                    "More than one tablet model " + suffix);
                CheckMergedBindings(baked,rig,suffix);
                foreach (var animator in baked.GetComponentsInChildren<Animator>(true)) animator.enabled = false;
                var driver = rig.transform.parent.gameObject.AddComponent<Animator>();
                driver.runtimeAnimatorController = controller;
                driver.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                Debug.Log("PLACEMENT_BAKE " + suffix + " fourHumanoidBones=true");
            }
            sample.gameObject.SetActive(false);
            AssetDatabase.SaveAssets();
            Require(EditorSceneManager.SaveScene(sample.gameObject.scene,
                "Assets/Editor/PocketMinerPlacementTest.unity"), "Fixture scene save failed");
            SessionState.SetBool(Flag, true);
            EditorApplication.EnterPlaymode();
        }
        catch (Exception ex) { Stop(false, ex.ToString()); }
    }

    static void CheckMergedBindings(GameObject avatar,VRCParentConstraint rig,string suffix)
    {
        var fx=avatar.GetComponent<VRCAvatarDescriptor>().baseAnimationLayers
            .Single(l=>l.type==VRCAvatarDescriptor.AnimLayerType.FX).animatorController;
        Require(fx!=null,"No merged FX on humanoid");
        var screen=rig.transform.Find("GripAdjust/Tablet/Screen").GetComponent<MeshRenderer>();
        var light=rig.GetComponentsInChildren<MeshRenderer>(true).Single(r=>r.name=="TouchLight").transform;
        var zones=rig.GetComponentsInChildren<VRCContactReceiver>(true).Where(r=>r.parameter.StartsWith("Touch_")).ToArray();
        var seen=new HashSet<string>();
        var frozen=new HashSet<bool>();
        var sources=new HashSet<int>();
        bool screenBound=false;
        foreach(var clip in fx.animationClips.Distinct())
        {
            var bindings=AnimationUtility.GetCurveBindings(clip);
            foreach(var binding in bindings.Where(b=>b.type==typeof(VRCParentConstraint) && b.path.EndsWith("TabletRig")))
            {
                Require(AnimationUtility.GetAnimatedObject(avatar,binding)==rig,"Unresolved FX constraint "+clip.name);
                float value=AnimationUtility.GetEditorCurve(clip,binding).Evaluate(0);
                if(binding.propertyName=="FreezeToWorld")frozen.Add(value>.5f);
                for(int i=0;i<4;i++)
                    if(binding.propertyName=="Sources.source"+i+".Weight" && value>.5f)sources.Add(i);
            }
            foreach(var binding in AnimationUtility.GetObjectReferenceCurveBindings(clip).Where(
                b=>b.path.EndsWith("/Tablet/Screen") && b.type==typeof(MeshRenderer)))
            {
                Require(AnimationUtility.GetAnimatedObject(avatar,binding)==screen,"Unresolved screen page "+clip.name);
                screenBound=true;
            }
            var position=bindings.Where(b=>b.path.EndsWith("/TouchLight") && b.type==typeof(Transform) &&
                b.propertyName.StartsWith("m_LocalPosition.")).ToDictionary(b=>b.propertyName);
            if(position.Count!=3)continue;
            float Axis(string axis)
            {
                var binding=position["m_LocalPosition."+axis];
                Require(AnimationUtility.GetAnimatedObject(avatar,binding)==light,"Unresolved light position "+clip.name);
                return AnimationUtility.GetEditorCurve(clip,binding).Evaluate(0);
            }
            var point=new Vector3(Axis("x"),Axis("y"),Axis("z"));
            foreach(var zone in zones)
            {
                var edge=zone.transform.localPosition+zone.transform.localRotation*Vector3.down*zone.size.y*.38f;
                if(Vector3.Distance(point,edge)<.0005f)seen.Add(zone.parameter);
            }
        }
        Require(frozen.Count==2 && sources.Count==4 && screenBound && seen.Count==9,
            "Merged FX "+suffix+" freezeValues="+frozen.Count+" sourceBindings="+sources.Count+
            " screen="+screenBound+" touchLights="+string.Join(",",seen));
        Debug.Log("PLACEMENT_MERGED_FX "+suffix+" worldAndFollow=true sources=4 screen=true feedback=9");
    }

    static void Stop(bool ok, string reason)
    {
        SessionState.EraseBool(Flag);
        if (ok) Debug.Log("PLACEMENT_SUITE_PASS " + reason);
        else Debug.LogError("PLACEMENT_SUITE_FAIL " + reason);
        EditorApplication.Exit(ok ? 0 : 1);
    }

    static void Update()
    {
        if (!SessionState.GetBool(Flag, false) || !EditorApplication.isPlaying || EditorApplication.isCompiling) return;
        try
        {
            if (steps == null) { steps = Both(); deadline = EditorApplication.timeSinceStartup + 180; }
            Require(EditorApplication.timeSinceStartup < deadline, "Runtime check timeout");
            if (Time.frameCount < nextFrame) return;
            if (!steps.MoveNext()) { Stop(true, "PC and Quest fixtures"); return; }
            nextFrame = Time.frameCount + Convert.ToInt32(steps.Current);
        }
        catch (Exception ex) { Stop(false, ex.ToString()); }
    }

    static IEnumerator Both()
    {
        Time.captureFramerate = 60;
        yield return 12;
        foreach (string suffix in new[] {"PC", "Quest"})
        {
            var fixture = Check(suffix);
            while (fixture.MoveNext()) yield return fixture.Current;
        }
    }

    static void SamePose(Transform rig, Vector3 position, Quaternion rotation, string stage)
    {
        float d = Vector3.Distance(rig.position, position);
        float a = Quaternion.Angle(rig.rotation, rotation);
        Require(d < .012f && a < 1.5f, stage + " drift " + d.ToString("F4") + " m, " + a.ToString("F2") + " deg");
    }

    static IEnumerator Check(string suffix)
    {
        var root = GameObject.Find("TabletProbe" + suffix);
        Require(root != null, "No play fixture " + suffix);
        var rig = root.GetComponentsInChildren<VRCParentConstraint>(true).Single(c => c.name == "TabletRig");
        var visual = rig.transform.Find("GripAdjust/Tablet");
        var driver = rig.transform.parent.GetComponent<Animator>();
        var anchor = Enumerable.Range(0, 4).Select(i => rig.Sources[i].SourceTransform).ToArray();
        var human = root.GetComponent<Animator>();
        var head = human.GetBoneTransform(HumanBodyBones.Head);
        var zones = visual.GetComponentsInChildren<VRCContactReceiver>(true).Where(r => r.parameter.StartsWith("Touch_")).ToArray();
        var grabs = visual.GetComponentsInChildren<VRCContactReceiver>(true)
            .Where(r => r.parameter == "PM_GrabNearL" || r.parameter == "PM_GrabNearR").ToArray();
        var tips = root.GetComponentsInChildren<VRCContactSender>(true).Where(s => s.name.StartsWith("PocketMinerIndex")).ToArray();
        Require(zones.Length == 9 && tips.Length == 2, "Expected nine tap zones and two actual fingertip senders");
        Require(grabs.Length >= 2 && grabs.All(r => r.localOnly && r.allowSelf && !r.allowOthers),
            "Grip contacts must be self-only for both hands");
        var light = visual.GetComponentsInChildren<MeshRenderer>(true).Single(r => r.name == "TouchLight");
        driver.SetBool("IsLocal", true);
        driver.SetBool("TabletShow", true);
        void Mode(int mode) { driver.SetInteger("TabletAttach", mode); }
        void Following(int index)
        {
            Require(!rig.FreezeToWorld && rig.IsActive, "Constraint not following source " + index);
            for(int j = 0; j < 4; j++)
                Require(Mathf.Abs(rig.Sources[j].Weight - (index == j ? 1f : 0f)) < .01f,
                    "Source weights for " + index + " were " + string.Join(",", Enumerable.Range(0,4).Select(s => rig.Sources[s].Weight)));
        }
        Mode(4);
        yield return 30;
        Following(3);
        Require(visual.gameObject.activeInHierarchy, "Tablet not shown");
        var screen = visual.Find("Screen").GetComponent<Renderer>();
        var face = screen.bounds.center;
        Vector3 fromEye = face - head.position;
        var lowerLeft = zones.Single(r => r.parameter == "Touch_Tab0").transform.position;
        var lowerRight = zones.Single(r => r.parameter == "Touch_Tab4").transform.position;
        var upperRight = zones.Single(r => r.parameter == "Touch_Act0").transform.position;
        var right = (lowerRight - lowerLeft).normalized;
        var up = Vector3.ProjectOnPlane(upperRight - lowerRight, right).normalized;
        var normal = Vector3.Cross(up, right);
        Debug.Log("PLACEMENT_VIEW " + suffix + " z=" + Vector3.Dot(fromEye,root.transform.forward) +
            " faceToEye=" + Vector3.Dot(normal, -fromEye.normalized) + " up=" + Vector3.Dot(up, root.transform.up));
        Require(Vector3.Dot(fromEye, root.transform.forward) > .12f && fromEye.magnitude < 1.8f, "View anchor behind or too far from humanoid");
        Require(Vector3.Dot(normal, -fromEye.normalized) > .50f && Vector3.Dot(up, root.transform.up) > .55f,
            "Tablet screen is sideways, upside down or facing away");

        Mode(5);
        yield return 10;
        Following(0);
        anchor[0].position += new Vector3(.28f, .14f, -.18f);
        anchor[0].rotation = Quaternion.AngleAxis(37f,Vector3.up) * anchor[0].rotation;
        yield return 7;
        Vector3 placed = rig.transform.position;
        Quaternion angle = rig.transform.rotation;
        Mode(3);
        yield return 8;
        Require(rig.FreezeToWorld, "Place did not freeze constraint");
        root.transform.position += new Vector3(1.8f, .25f, -.74f);
        root.transform.rotation = Quaternion.AngleAxis(66f, Vector3.up) * root.transform.rotation;
        anchor[0].position += Vector3.forward * .27f;
        yield return 8;
        SamePose(rig.transform, placed, angle, "walk/turn after first placement");

        int hits = 0;
        foreach (var tip in tips)
        {
            var restore = tip.transform.position;
            foreach (var zone in zones)
            {
                Require(zone.collisionTags.Intersect(tip.collisionTags).Any(), "Wrong fingertip tags " + zone.name);
                Vector3 start=zone.transform.position;
                tip.transform.position += zone.transform.position - tip.transform.TransformPoint(tip.position);
                Physics.SyncTransforms();
                yield return 8;
                float score=zone.CalculateProximity(tip);
                var neighbors=zones.Where(r=>r!=zone)
                    .Select(r=>(name:r.name,value:r.CalculateProximity(tip))).Where(p=>p.value>0).ToArray();
                if(score<=0 || neighbors.Length!=0)
                {
                    Transform tr=tip.rootTransform!=null?tip.rootTransform:tip.transform;
                    Transform zr=zone.rootTransform!=null?zone.rootTransform:zone.transform;
                    Vector3 actual=tr.TransformPoint(tip.position);
                    throw new InvalidOperationException("Frozen tablet touch "+zone.name+" / "+tip.name+
                        " score="+score+" neighbors="+string.Join(",",neighbors.Select(n=>n.name+"="+n.value))+
                        " fingertip-to-zone="+(actual-zr.TransformPoint(zone.position)).ToString("F4")+
                        " screenMotion="+(zone.transform.position-start).ToString("F4")+
                        " boxSize="+zone.size.ToString("F4")+" boxScale="+zr.lossyScale.ToString("F4")+
                        " boxRoot="+zr.name+" tipRadius="+tip.radius+" tipScale="+tr.lossyScale.ToString("F4")+
                        " tipRoot="+tr.name+" rigDrift="+Vector3.Distance(rig.transform.position,placed)+
                        " rigRotationDrift="+Quaternion.Angle(rig.transform.rotation,angle));
                }
                hits++;
            }
            tip.transform.position = restore;
        }
        SamePose(rig.transform, placed, angle, "touching frozen display");
        foreach(var side in new[]{"L","R"})
        {
            var palm = root.GetComponentsInChildren<VRCContactSender>(true).Single(s=>s.name=="PM_Palm"+side);
            var grab = grabs.Single(g=>g.parameter=="PM_GrabNear"+side);
            var other = grabs.Single(g=>g!=grab);
            Require(palm.collisionTags.Intersect(grab.collisionTags).Any() &&
                !palm.collisionTags.Intersect(other.collisionTags).Any(), "Palm tag routing " + side);
            var restore=palm.transform.position;
            palm.transform.position += grab.transform.position - palm.transform.TransformPoint(palm.position);
            Physics.SyncTransforms();
            yield return 8;
            Require(grab.CalculateProximity(palm)>0, "No SDK palm contact at visible handle " + side);
            var middle = zones.Single(z=>z.parameter=="Touch_Act1").transform.position;
            palm.transform.position += middle - palm.transform.TransformPoint(palm.position);
            Physics.SyncTransforms();
            yield return 8;
            Require(grab.CalculateProximity(palm)<=0,"Palm on screen also triggers grip at action button " + side);
            palm.transform.position=restore;
        }
        var tab = zones.Single(z => z.parameter == "Touch_Tab2");
        driver.SetBool(tab.parameter, true);
        yield return 4;
        Require(light.gameObject.activeInHierarchy, "No visual confirmation on placed tablet");
        driver.SetBool(tab.parameter, false);
        yield return 4;
        Require(!light.gameObject.activeSelf, "Touch light not released");

        Mode(6);
        yield return 9;
        Following(1);
        Require(Vector3.Distance(rig.transform.position, placed) > .1f, "Retrieve did not lift tablet from original position");
        var before = rig.transform.position;
        var beforeRotation = rig.transform.rotation;
        var nudge = new Vector3(-.21f,.27f,.16f);
        anchor[1].position += nudge;
        yield return 6;
        SamePose(rig.transform, before+nudge, beforeRotation, "following right hand");
        anchor[1].rotation = Quaternion.AngleAxis(45f,Vector3.up) * anchor[1].rotation;
        yield return 6;
        Require(Quaternion.Angle(beforeRotation, rig.transform.rotation) > 35f, "Right hand could not rotate tablet");
        placed = rig.transform.position; angle = rig.transform.rotation;
        Mode(3);
        yield return 8;
        root.transform.RotateAround(root.transform.position,Vector3.up,-47f);
        root.transform.position -= Vector3.right * 1.1f;
        yield return 8;
        SamePose(rig.transform, placed, angle, "second placement");

        driver.SetBool("TabletShow", false);
        yield return 8;
        Require(rig.gameObject.activeInHierarchy && !visual.gameObject.activeInHierarchy, "Hide disabled rig or left tablet visible");
        Mode(4);
        driver.SetBool("TabletShow", true);
        yield return 30;
        Require(visual.gameObject.activeInHierarchy, "Restore did not show tablet");
        Following(3);
        foreach (var pair in new[] {(mode:0,source:0), (mode:1,source:1), (mode:2,source:2)})
        {
            Mode(pair.mode);
            yield return 7;
            Following(pair.source);
        }
        driver.SetBool("TabletShow",false);
        yield return 6;
        driver.SetBool("IsLocal",false);
        Mode(3);
        driver.SetBool("TabletShow",true);
        yield return 35;
        Require(rig.FreezeToWorld && visual.gameObject.activeInHierarchy, "World-mode draw on remote client");
        var displayed=visual.Find("Screen").GetComponent<Renderer>().bounds.center;
        Require(Vector3.Distance(displayed,head.position)<1.8f && Vector3.Dot(displayed-head.position,root.transform.forward)>.12f,
            "Late draw froze at origin or old position");
        placed=rig.transform.position;angle=rig.transform.rotation;
        root.transform.position+=Vector3.left*1.4f;
        yield return 8;
        SamePose(rig.transform,placed,angle,"late remote draw");
        Debug.Log("PLACEMENT_PASS " + suffix + " fingerPoints=" + hits + " neighborHits=0 palmContacts=2 twoPlacements=true retrieve=true visibility=true lateDraw=true");
    }
}
