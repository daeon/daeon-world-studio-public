# What the eagle taught us

A player wants to feel the bird climb with each beat and then settle into rising air. The renderer demo and the game both show a flapping bird. That is where the similarity stops being a useful argument.

## Test the first explanation

At [the studied revision](https://github.com/WilliamLiu-1997/Gaussian-Splat-Lite/tree/3197d6b054b6245acf386552718b5fd41519179c/examples/examples/infinite-meadow), the flight module computes motion and the bird consumes it. Skipping the stroke update in a matched flat-ground controller test left the trajectory identical. That direction is a sensible choice for a scenic flythrough. In the host game, the existing downstroke already spends energy. Adding a second impulse would count it twice.

For the game, keep start speed and height, still air, input and tick count identical. Three seconds of full climb at 18 m/s in the v4 controller gained 12.52 m with a charged reserve and 5.06 m without it. Both climbed because speed can buy height. The difference in specific mechanical energy was roughly 75 J/kg. This is an isolated model comparison, not a claim about animal physiology or a gain over v3.2. Run your own control on current code.

## Change the variable that failed

- In a bank the inside wing could reach farther than the outer wing. Compare both turn signs and a straight glide. Redistribute the reach and loading while keeping the rig budget. Let the hand follow the shoulder and make the tail fan on approach. Compare the eye line in world space.
- A small residual beat persisted in strong air. Estimate how much sink the air must cover at this speed and bank. Finish the asked-for burst, then rest when the surplus is stable. Use a lower exit threshold and test a tight turn on the thermal edge. Releasing effort and diving must still work. The energy balance belongs to the host.
- The field needs a witness. Compare inexpensive, seeded, elongated splats against point markers. Preserve the open gap through the pass and depth-test against the eagle. Make fewer cues available at low detail without changing the wind. A local batch is sufficient here. The decision could reverse for a scanned mountain range or a camera flying through dense cloud.
- An incorrect camera can hide a successful stroke. Check projected wing extent in portrait and landscape with steering, reduced motion, interruption and recovery. If the fixed view works, vary the camera alone.

## What to carry forward

An independent heat map or temporary marker can distinguish a weak field from an invisible field. If no moving air is simulated, either keep the layer decorative or introduce a host rule before promising the player a climb. Apply the same distinction to a ferry wake, a contact shadow or a dust trail.

Try [the paired review](wing-review.json) with the optional checker. It describes a pose and visual layer consuming stable host state. A change to actual effort requires runtime and simulation ownership as well. A shader test verifies a draw. A physics replay verifies state. Assess integrated readability on the target device before claiming it.
