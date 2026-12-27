// Ambient occlusion from the circular contact patch under the foot.
    if tag==3. {
        let d=max(0., length(s.p.xz)-1.09);
        rgb*=(1.-.91*exp(-d*7.))*.28;
    }
