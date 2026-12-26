// Logic Patch Rev E and F. All individual parts print as oriented, flat on the bed.
include <placement.scad>
$fn=48;
floor_h=3;
deck=10;
bay=board+28.5;
tray_w=59;
tray_d=44;
tray_h=17;
lid_z=21;
lid_h=3;
screws=[16,84];
eps=0.1;

module rounded(w,d,h,r=2) {
    hull() for(x=[r,w-r],y=[r,d-r]) translate([x,y]) cylinder(r=r,h=h);
}
module clearance() {
    // Open to the top so an already terminated cable can be installed.
    translate([cable-5,board-1,12]) cube([10,14,16]);
}
module base(){
    difference(){
        union(){
            translate([-3,-3]) rounded(board+6,board+57, floor_h,5);
            // Rim below the front face of the PCB.
            translate([0,0,floor_h-eps]) difference(){
                translate([-3,-3]) rounded(board+6,board+6,deck-floor_h+eps,5);
                translate([-.6,-.6,-eps]) cube([board+1.2,board+1.2,deck]);
            }
            for(p=posts) translate([p.x,p.y,floor_h-eps]) cylinder(d=6.6,h=deck-floor_h+eps);
            // The battery cover and guide walls sit outside the PCB envelope.
            translate([9,board+3,floor_h-eps]) difference(){
                rounded(82,51,lid_z-floor_h+eps,4);
                translate([2,2,-eps]) rounded(78,47,lid_z,2);
            }
            for(x=screws) translate([x,bay,floor_h-eps]) cylinder(d=8,h=lid_z-floor_h+eps);
            for(x=[18,82], y=[bay-17,bay+17])
                translate([x,y,floor_h-eps]) cylinder(d=4,h=8);
        }
        clearance();
        for(p=posts) translate([p.x,p.y,-eps]){
            cylinder(d=3.4,h=deck+2);
            cylinder(d=6.6,h=2.1+eps);
        }
        for(x=screws) translate([x,bay,7]) cylinder(d=2.5,h=18);
        for(x=[6,94], y=[10,144]) translate([x,y,-eps]) cylinder(d=10,h=.55+eps);
    }
}
module tray(){
    difference(){
        translate([50-tray_w/2,bay-tray_d/2]) rounded(tray_w,tray_d,tray_h,2);
        translate([50-tray_w/2+2,bay-tray_d/2+2,2]) rounded(tray_w-4,tray_d-4,tray_h,1);
        translate([0,0,-floor_h]) clearance();
        // Two vertical tie slots through the front wall for lead strain relief.
        for(x=[cable-7,cable+7]) translate([x-1,bay-tray_d/2-1,4]) cube([2,4,4]);
    }
}
module lid(){
    difference(){
        translate([9,board+3]) rounded(82,51,lid_h,4);
        for(x=screws) translate([x,bay,-eps]) cylinder(d=3.5,h=lid_h+2*eps);
    }
}
module pcb(){
    translate([0,0,deck]) difference(){
        cube([board,board,1.6]);
        for(p=posts) translate([p.x,p.y,-eps]) cylinder(d=3.2,h=2);
    }
}
module holder(){
    translate([50-26.32,bay-18.75,floor_h+2]) cube([52.64,37.5,13]);
}
module fitted_tray(){translate([0,0,floor_h]) tray();}
module fitted_lid(){translate([0,0,lid_z]) lid();}
base();
