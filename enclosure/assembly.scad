use <model.scad>
include <placement.scad>
// Placement preview. Component shapes are simplified, not supplier models.
function shade(n,r)=
    n==9 ? "Gold" :
    n>=10 && n<=17 ? "SeaGreen" :
    n>=18 && n<=20 ? (r==0?"Silver":r==1?"Crimson":r>=10?"RoyalBlue":"#202833") :
    n==24 || (n==25 && r==0) ? "Silver" :
    n>=25 ? "RoyalBlue" : "#202833";
module item(p){
    id=p[0]; kind=p[1];
    translate([p[2],p[3],11.6]) rotate([0,0,p[4]]) {
        if(kind=="header"){
            n=parse(id);
            rows=n<=8?10:n==9?8:n<=17?2:n<=20?12:n==24?4:2;
            cols=n<=8?2:1;
            for(r=[0:rows-1])color(shade(n,r))
                translate([-1.25,-1.25-r*2.54,0]) cube([cols*2.54,2.54,2.5]);
            color("Wheat") for(r=[0:rows-1],s=[0:cols-1])
                translate([2.54*s-.32,-2.54*r-.32,2.5]) cube([.64,.64,6]);
        }
        if(kind=="U")color("#202733")difference(){
            translate([-1.2,-24,0])cube([10,25.2,5]);
            for(x=[0,7.62],y=[0:9])translate([x,-y*2.54,4])cylinder(d=1.6,h=2,$fn=10);
        }
        if(kind=="SW"){
            color("Silver")translate([-2.3,-2.15])cube([8.6,4.3,4]);
            color("#242735")translate([-.5,-1.2,4])cube([3,2.4,3]);
        }
        if(kind=="RN")color("Orange")translate([-1.2,-1.25])cube([id=="RN9"?22.8:27.9,2.5,5]);
        if(kind=="R")color("BurlyWood")cylinder(d=1.6,h=4,$fn=12);
        if(kind=="D")color(id=="D11"?"LimeGreen":id=="D9"||id=="D10"?"Black":"Crimson")
            translate([-.5,-.9])cube([3.8,1.8,5]);
        if(kind=="power")color("White")translate([-2,-2.8])cube([6,4.5,6]);
        if(kind=="F")color("Gold")translate([-1.15,-1.55])cube([7.4,3.1,12.7]);
        if(kind=="C")color("SteelBlue")translate([1.2,0])cylinder(d=id=="C6"?5:3,h=id=="C6"?9:4);
    }
}
function parse(s)=len(s)==2?ord(s[1])-48:(ord(s[1])-48)*10+ord(s[2])-48;
color("#28405a")base();
color("#167162")pcb();
for(p=parts)item(p);
color("#ffa534")fitted_tray();
color("DimGray")holder();
color("#416486")translate([0,0,exploded?28:0])fitted_lid();
