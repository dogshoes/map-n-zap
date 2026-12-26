### CyeCom.ocx
 
This control allows you to communicate with the robot from a Visual Basic, Visual C++ or other program.
 
#### Version Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>String</dd>
  <dt>Description</dt>
  <dd>Stores the version information for CyeCom.ocx</dd>
</dl>

#### X Property

<dl>
  <dt>Access</dt>
  <dd>Read Only</dd>
  <dt>Data Type</dt>
  <dd>Long integer</dd>
  <dt>Units</dt>
  <dd>0.1&quot;</dd>
  <dt>Description</dt>
  <dd>This property stores the robot&apos;s X coordinate.  One unit is 0.1 inches.  To update the robot&apos;s X or Y position, use the SetPosition Method.  To make the robot go to a particular (X,Y) position, use the MoveTo Method.</dd>
</dl>

See also:
* Y Property 
* Heading Property 
* Robot Coordinates 
* SetPosition Method
* MoveTo Method 

 
#### Y Property

<dl>
  <dt>Access</dt>
  <dd>Read Only</dd>
  <dt>Data Type</dt>
  <dd>Long integer</dd>
  <dt>Units</dt>
  <dd>0.1&quot;</dd>
  <dt>Description</dt>
  <dd>This property stores the robot&apos;s Y coordinate. One unit is 0.1 inches. To update the robot&apos;s X or Y position, use the SetPosition Method.  To make the robot go to a particular (X,Y) position, use the MoveTo Method.</dd>
</dl>

See also:
* X Property 
* Heading Property 
* Robot Coordinates
* SetPosition Method 
* MoveTo Method 
 
#### Heading Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>Double</dd>
  <dt>Units</dt>
  <dd>Radians</dd>
  <dt>Description</dt>
  <dd><p>Reading this property returns the robot&apos;s current heading.  The value is in radians.</p>
      <p>Writing to this property sets the robot&apos;s heading.  Use this when correcting the robot&apos;s heading.  To rotate the robot, use the TurnTo method.</p></dd>
</dl>

See also:
* X Property 
* Y Property 
* Robot Coordinates
* TurnTo Method 
 
#### RadioLevel Property

<dl>
  <dt>Access</dt>
  <dd>Read Only</dd>
  <dt>Data Type</dt>
  <dd>Float</dd>
  <dt>Units</dt>
  <dd>Percent</dd>
  <dt>Description</dt>
  <dd>This property stores the radio level.  It reflects the quality of the radio connection between the robot and PC.  It is the percentage of the last ten radio messages successfully transmitted and received.  Whenever the RadioLevel property changes the RadioLevelChange Event is fired.</dd>
</dl>

See also:
* RadioLevelChange Event
 
#### BatteryLevel Property

<dl>
  <dt>Access</dt>
  <dd>Read Only</dd>
  <dt>Data Type</dt>
  <dd>Float</dd>
  <dt>Units</dt>
  <dd>Volts</dd>
  <dt>Description</dt>
  <dd>This property stores the robot&apos;s battery voltage.  When the battery level dips to around 11V, the robot should be recharged.  The battery level is also reported in the RobotStatusChange Event.</dd>
</dl>

See also:
* RobotStatusChange Event
 
#### ResponseTimeout Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>Long integer</dd>
  <dt>Units</dt>
  <dd>Milliseconds</dd>
  <dt>Description</dt>
  <dd>This property sets the amount of time the PC waits for the robot to respond to a message before timing out and sending another message.  The value is in milliseconds.</dd>
</dl>
 
#### RetryLimit Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>Long integer</dd>
  <dt>Description</dt>
  <dd>This property is the number of times the PC will try to retransmit a packet to the robot before giving up and resetting the communications.  When the retry limit is reached, all unsent commands in the buffer are purged.  If this property is set to 0, the retry limit is infinite.</dd>
</dl>

#### CommState Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>Short integer</dd>
  <dt>Description</dt>
  <dd><p>This property stores the state of the communications with the robot.  It can have the following values:</p>
    <table>
      <thead>
        <tr>
          <th>CommState Value</th><th>Description</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>0</td><td>Initiating startup sequence</td>
        </tr>
        <tr>
          <td>1</td><td>Acknowledge start sequence</td>
        </tr>
        <tr>
          <td>2</td><td>Connected and operational state</td>
        </tr>
        <tr>
          <td>3</td><td>Waiting for receipt acknowledge</td>
        </tr>
      </tbody>
    </table>
    <p>Whenever the CommState property is updated, the CommStateChange Event is fired.</p></dd>
</dl>

See also:
* CommStateChange Event
 
#### RightCurrent Property

<dl>
  <dt>Access</dt>
  <dd>Read Only</dd>
  <dt>Data Type</dt>
  <dd>Float</dd>
  <dt>Units</dt>
  <dd>Amps</dd>
  <dt>Description</dt>
  <dd>This property stores the current going to the robot&apos;s right motor.  Its range is around 0 – 3 A.  The right current is also reported in the RobotStatusChange Event.</dd>
</dl>

See also:
* LeftCurrent Property 
* RobotStatusChange Event
 
#### LeftCurrent Property

<dl>
  <dt>Access</dt>
  <dd>Read Only</dd>
  <dt>Data Type</dt>
  <dd>Float</dd>
  <dt>Units</dt>
  <dd>Amps</dd>
  <dt>Description</dt>
  <dd>This property stores the current going to the robot&apos;s left motor. Its range is around 0 – 3 A.   The left current is also reported in the RobotStatusChange Event.</dd>
</dl>

See also:
* RightCurrent Property 
* RobotStatusChange Event
 
#### RightVelocity Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>Short integer</dd>
  <dt>Units</dt>
  <dd>0.1&quot; / s</dd>
  <dt>Description</dt>
  <dd>When this property is read, it returns the right wheel&apos;s velocity.  When this property is set, it makes the right wheel move with the given velocity.  The units are 0.1&quot; / s.  The right velocity is also reported in the RobotStatusChange Event.</dd>
</dl>

See also:
* LeftVelocity Property 
* RobotStatusChange EventSetWheelVelocities Method 
 
#### LeftVelocity Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>Short integer</dd>
  <dt>Units</dt>
  <dd>0.1&quot; / s</dd>
  <dt>Description</dt>
  <dd>When this property is read, it returns the left wheel&apos;s velocity.  When this property is set, it makes the left wheel move with the given velocity.  The units are 0.1&quot; / s.  The left velocity is also reported in the RobotStatusChange Event.</dd>
</dl>

See also:
* RightVelocity Property 
* RobotStatusChange EventSetWheelVelocities Method
 
#### NumRobots Property

<dl>
  <dt>Access</dt>
  <dd>Read / Write</dd>
  <dt>Data Type</dt>
  <dd>Short integer</dd>
  <dt>Description</dt>
  <dd>This property is not implemented.</dd>
</dl>

#### SetHeadingCorrectionFactor Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetHeadingCorrectionFactor(short HeadingCorrectionFactor);</dd>
  <dt>Parameters</dt>
  <dd><em>HeadingCorrectionFactor</em> - Refer to the description below.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>The heading correction factor&apos;s purpose is to compensate for wheel slip while the robot is turning.  Its value is different for different floor types.  Follow these steps to calculate the heading correction factor for a given surface:</p>
    <ol>
      <li>Set the heading correction factor to zero.  This disables the slip compensation algorithm.</li>
      <li>Set the robot&apos;s heading to 0.</li>
      <li>Turn the robot until it completes one full rotation.  A good way to do this is to align the robot with a line on the floor.  Set the velocity at the right wheel to +150 and the left wheel to -150.  Stop the robot when it rotates 360 degrees.  Then by hand align the robot with the line.  Make sure the wheels don&apos;t slip when you align the robot by hand.</li>
      <li>Record the robot&apos;s final heading.</li>
      <li>Calculate the total number of radians the robot thinks it has rotated.</li>
      <li>Repeat steps 2 through 5 several times.</li>
      <li>Find the average total number of radians the robot thinks it rotated.</li>
      <li>Heading Correction Factor = Average / (2*pi – Average).  Average is the average total rotation found in step 7.</li>
    <ol>
  <p>To check your Heading Correction Factor, set the heading correction factor to that value then rotate the robot 360 degrees.  See if the heading the before and after the 360 are approximately the same.</p></dd>
</dl>
 
#### SetFlipHandle Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetFlipHandle(long FlipHandle);</dd>
  <dt>Parameters</dt>
  <dd><em>FlipHandle</em> - 1 to enable, 0 to disable.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>Whenever the robot is told to move to an (X,Y) destination, it acts as if there is a bungee chord stretched between the destination and a handle connected to the robot&apos;s center.  The flip handle property effects how the robot moves backwards.  If flip handle is disabled, when the robot tries to move to a point behind it, the robot will tend to turn around to face the destination.  See figure 1.  If flip handle is enabled, when the robot moves to a point behind it, the robot will move backwards without turning around.  See figure 2.  The flip handle property is useful when using the MoveTo and FollowPath Methods.</p>
  <p><img src="https://raw.github.com/dogshoes/map-n-zap/screenshots/wiki/no-flip-handle.png" /></p>
  <p>Figure 1: With flip handle disabled, the robot will flip around when dragged to a point behind it.</p>
  <p><img src="https://raw.github.com/dogshoes/map-n-zap/screenshots/wiki/flip-handle.png" /></p>
  <p>Figure 2: With flip handle set, the robot will move backwards when dragged to a point behind it.</p></dd>
</dl>
 
#### TurnTo Method

<dl>
  <dt>Declaration</dt>
  <dd>void TurnTo(double Heading, short Speed);</dd>
  <dt>Parameters</dt>
  <dd><em>Heading</em> - Heading to turn to in radians.<br />
      <em>Speed</em> - Speed to turn with in 0.1&quot; / s units.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method causes the robot to turn to the given heading.  It turns by moving the left and right wheels in opposite directions at speed <em>Speed</em> until it reaches the destination heading.</dd>
</dl>
 
#### SetPWM Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetPWM(short RightPWM, short LeftPWM);</dd>
  <dt>Parameters</dt>
  <dd><em>RightPWM</em> - PWM for the right wheel.  Range –1000 to 1000.<br />
      <em>LeftPWM</em> - PWM for the left wheel.  Range –1000 to 1000.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>The robot&apos;s motors are controlled by PWM.  PWM, or Pulse Width Modulation, is a square wave input to the motor driver.  Adjusting the PWM means adjusting the square wave&apos;s duty cycle.  The longer the square wave is &quot;on&quot; in one period, the harder the motor driver drives the motor.  You can adjust the pwm to the motor by using the SetPWM method.  Positive values drive the motor forward, and negative values drive the motor backward.</dd>
</dl>
 
#### Stop Method

<dl>
  <dt>Declaration</dt>
  <dd>void Stop();</dd>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method stops the robot.  If the robot was executing an instruction, it will stop.</dd>
</dl>

#### Pause Method

<dl>
  <dt>Declaration</dt>
  <dd>void Pause();</dd>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method pauses the robot.  If the robot was executing an instruction, it will pause until given a Resume command or told to Stop.</dd>
</dl>
 
#### Resume Method

<dl>
  <dt>Declaration</dt>
  <dd>void Resume();</dd>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>If the robot was paused, this command makes the robot resume execution of its last instruction.</dd>
</dl>
 
#### SetBuzzerFrequency Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetBuzzerFrequency(short BuzzerFrequency);</dd>
  <dt>Parameters</dt>
  <dd><em>BuzzerFrequency</em> - Buzzer&apos;s frequency in Hz.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method makes the robot&apos;s buzzer buzz at the given frequency.  The range is about 0 – 2.5 KHz.  At higher frequencies, the resolution is very coarse.</dd>
</dl>
 
#### SetBuzzerOn Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetBuzzerOn(long BuzzerOn);</dd>
  <dt>Parameters</dt>
  <dd><em>On</em> - 1 to turn the buzzer on, 0 to turn the buzzer off.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method simply turns the buzzer on or off.  When on, the buzzer&apos;s frequency is set to 2 KHz.</dd>
</dl>

#### FollowPath Method

<dl>
  <dt>Declaration</dt>
  <dd>void FollowPath(short Speed);</dd>
  <dt>Parameters</dt>
  <dd><em>Speed</em> - The speed to follow the path with.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method tells the robot to start following a previously downloaded path.  The <em>Speed</em> parameter tells the robot how fast it should follow the path.</dd>
</dl>
 
#### SetHandleLength Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetHandleLength(short HandleLength);</dd>
  <dt>Parameters</dt>
  <dd><em>HandleLength</em> - The length of the robot&apos;s handle in 0.1&quot; units.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>Whenever the robot is trying to move to a given point, it acts as if there is a bungee chord stretched between the destination and a handle connected to the center of the robot.  The SetHandleLength method sets the length of that handle.  This handle length only applies when using the MoveTo Method.  When the robot is following a path, the handle has a fixed 0.8&quot; length.</dd>
</dl>
 
#### SetMotorControlConstants Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetMotorControlConstants(short Kp, short Ki, short Kd, short Kb, short Kpwm);</dd>
  <dt>Parameters</dt>
  <dd><em>Kp</em> - Proportional term (default: 3).<br/>
      <em>Ki</em> - Integral term (default: 6).<br />
      <em>Kd</em> - Differential term (default: 5).<br />
      <em>Kb</em> - Strength of the bungee (default: 8).<br />
      <em>KPwm</em> - Averaging term (default: 0).</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>Whenever the robot is moving to a destination point or heading, it controls the velocities at each wheel to reach the destination.  The terms <em>Kp</em>, <em>Ki</em>, <em>Kd</em> and <em>KPwm</em> effect how the velocity is controlled at each motor.</p>
  <p>Every 5ms the robot adjusts the PWM (see the SetPWM Method) to each motor.  The control equation looks like the following:</p>
  <p>NewPWM = (<em>Kp</em> * (<em>VelocityWanted</em> - <em>Velocity</em>) + <em>Ki</em> * <em>IntegralTerm</em> - <em>Acceleration</em> * <em>Kd</em> + <em>KPwm</em> * <em>OldPWM</em>) / (1 + <em>KPwm</em>)</p>
  <ul>
    <li><em>VelocityWanted</em> is the target velocity.</li>
    <li><em>Velocity</em> is the wheel&apos;s current velocity.</li>
    <li><em>IntegralTerm</em> is a term that gets added to every time the control equation is evaluated.  <em>IntegralTerm</em> = <em>IntegralTerm</em> + <em>VelocityWanted</em> – <em>Velocity</em>.  So the Integral term grows if the wheel is going too slow, and shrinks if it is going too fast.</li>
    <li><em>Acceleration</em> is the acceleration of the wheel.</li>
    <li><em>OldPWM</em> is the old PWM value for the motor.</li>
    <li><em>Kb</em> adjusts the strength of the bungee that pulls the robot along.  If the distance between the end of the robot&apos;s handle and the robot&apos;s destination remains constant, a larger <em>Kb</em> value makes the robot move faster than a smaller <em>Kb</em>.</li>
  </ul>
  <p>These control constants only apply when the robot is using the MoveTo Method.  Whenever the robot is following a path, the motor control constants are set to a fixed value.</p></dd>
</dl>
 
#### MoveCurve Method

<dl>
  <dt>Declaration</dt>
  <dd>void MoveCurve(double Heading, short Speed, short Diameter);</dd>
  <dt>Parameters</dt>
  <dd><em>Heading</em> - Heading to turn to in radians.<br />
      <em>Speed</em> - Speed to turn with in 0.1&quot; / s.<br />
      <em>Diameter</em> - Diameter of the curve in 0.1&quot; units.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method makes the robot move in a circular path until it reaches the given heading.  The diameter of the circular path is given by <em>Diameter</em>, and the travel speed is given by <em>Speed</em>.</dd>
</dl>
 
#### MoveStraight Method

<dl>
  <dt>Declaration</dt>
  <dd>void MoveStraight(short Speed, double Heading);</dd>
  <dt>Parameters</dt>
  <dd><em>Speed</em> - Speed to move forward in 0.1&quot; / s
      <em>Heading</em> - Heading to move straight in radians</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This instruction makes the robot move in a straight line with a given speed.  The direction to move is given by <em>Heading</em>.  The robot first rotates to <em>Heading</em> then moves in a straight line in that direction.  This is very similar to the MoveDirection Method.</dd>
</dl>

#### SetMaxSpeed Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetMaxSpeed(short MaxSpeed);</dd>
  <dt>Parameters</dt>
  <dd><em>MaxSpeed</em> - The maximum speed either wheel can move in 0.1&quot; / s units.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method sets the maximum speed either wheel can go.  You can use this method to slow down the robot while you&apos;re testing a new program, or when the robot is moving through a treacherous area.  <em>MaxSpeed</em> is in 0.1&quot; / s units.</dd>
</dl>
 
#### SetWheelVelocities Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetWheelVelocities(short RightVelocity, short LeftVelocity);</dd>
  <dt>Parameters</dt>
  <dd><em>RightVelocity</em> - The velocity for the right wheel to move in 0.1&quot; / s units.<br />
      <em>LeftVelocity</em> - The velocity for the left wheel to move in 0.1&quot; / s units.<br />
      The range of these values is around –360 to 360</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method sets the velocity at each wheel.</dd>
</dl>
 
#### SetObstacleSensitivity Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetObstacleSensitivity(short Sensitivity);</dd>
  <dt>Parameters</dt>
  <dd><em>Sensitivity</em> - Obstacle detection sensitivity.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>This method sets how sensitive the robot is to obstacles.  Lower sensitivity means the robot has to hit an obstacle harder before detecting it.  Setting the robot&apos;s obstacle sensitivity to high can cause the robot to detect imaginary obstacles.  If the sensitivity is set to 0 (None), the only time the robot will detect an obstacle is if there is a dangerous amount of current going to either motor.</p>
  <table>
    <thead>
      <tr>
        <th>Sensitivity Value</th><th>Result</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>0</td><td>No obstacle sensitivity.  Only detect an obstacle on over current.</td></tr>
      <tr><td>1</td><td>Low sensitivity.</td></tr>
      <tr><td>2</td><td>Medium sensitivity.</td></tr>
      <tr><td>3</td><td>High sensitivity.</td></tr>
    </tbody>
  </table>
  </dd>
</dl>

#### MoveTo Method

<dl>
  <dt>Declaration</dt>
  <dd>void MoveTo(double X, double Y, short Speed);</dd>
  <dt>Parameters</dt>
  <dd><em>X</em> - X position to move to in 0.1&quot; units.<br />
      <em>Y</em> - Y position to move to in 0.1&quot; units.<br />
      <em>Speed</em> - Speed to move with in 0.1&quot; / s units.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method makes the robot move to the (<em>X</em>, <em>Y</em>) position at the given speed.</dd>
</dl>
 
#### SetPosition Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetPosition(long X, long Y);</dd>
  <dt>Parameters</dt>
  <dd><em>X</em> - The robot&apos;s X position in 0.1&quot; units.<br />
      <em>Y</em> - The robot&apos;s Y position in 0.1&quot; units.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method sets the robot&apos;s (<em>X</em>, <em>Y</em>) position.  This function is used when the robot&apos;s calculated position is wrong and must be corrected.</dd>
</dl>
 
#### LoadPathSegment Method

<dl>
  <dt>Declaration</dt>
  <dd>void LoadPathSegment(long PurgeOld, LPDISPATCH PathObject);</dd>
  <dt>Parameters</dt>
  <dd><em>PurgeOld</em> - 1 if the old path segments should be purged.  0 if not.<br />
      <em>PathObject</em> - The CyePath object to download to the robot.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>This method downloads a path segment to the robot.  The <em>PurgeOld</em> parameter tells the robot whether it should purge any old path segments from its buffer.</p>
  <p>The CyeCom Test VB project has a good example of how to create and use paths.</p></dd>
</dl>
 
#### MoveDirection Method

<dl>
  <dt>Declaration</dt>
  <dd>void MoveDirection(short Speed, double Heading);</dd>
  <dt>Parameters</dt>
  <dd><em>Speed</em> - The speed to move with in 0.1&quot; / s units.
      <em>Heading</em> - The direction to move (in radians).</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method makes the robot move in a given direction with a given speed.  This is very similar to the MoveStraight Method.</dd>
</dl>
 
#### RequestState Method

<dl>
  <dt>Declaration</dt>
  <dd>void RequestState();</dd>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method instructs the robot to send its current state.  The robot responds with messages reporting its position, heading, wheel velocities, motor currents, battery level, charging state, software revision, the amount of time It has been on and if it is on or off the home base.  These messages trigger the RobotStatusChange Event, BatteryChargingStateChange Event, SoftwareRevNumber Event, RobotOnTime Event and OnHomeBase Event.</dd>
</dl>
 
#### PowerDown Method

<dl>
  <dt>Declaration</dt>
  <dd>void PowerDown();</dd>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method instructs the robot to turn itself off.</dd>
</dl>
 
#### SendMessage Method

<dl>
  <dt>Declaration</dt>
  <dd>void SendMessage(const VARIANT& MsgData);</dd>
  <dt>Parameters</dt>
  <dd>MsgData: the message to send to the robot</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>Do not use this method.</dd>
</dl>
 
#### GetCommPort Method

<dl>
  <dt>Declaration</dt>
  <dd>CString GetCommPort();</dd>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Returns</dt>
  <dd>This method returns a string identifying which COM port is being used.</dd>
  <dt>Description</dt>
  <dd>The method returns a string with the COM port used by CyeCom.  It can be &quot;COM1&quot;, &quot;COM2&quot;, &quot;COM3&quot; or &quot;COM4&quot;</dd>
</dl>
 
#### SetCommPort Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetCommPort(LPCTSTR NewPort);</dd>
  <dt>Parameters</dt>
  <dd>NewPort: The COM port to use</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>Sets the COM port CyeCom uses to communicate with the robot.  It can be &quot;COM1&quot;, &quot;COM2&quot;, &quot;COM3&quot; or &quot;COM4&quot;</dd>
</dl>
 
#### SquareToWall Method

<dl>
  <dt>Declaration</dt>
  <dd>void SquareToWall(double Heading, float TravelTime, long SlipperySurface);</dd>
  <dt>Parameters</dt>
  <dd><em>Heading</em> - Direction to the wall in radians.
      <em>TravelTime</em> - Time to move forward trying to find the wall in seconds.
      <em>SlipperySurface</em> - 1 if the robot is on a slippery surface, 0 if not.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>This method instructs the robot to square up to a wall using the following algorithm:</p>
  <p><img src="https://raw.github.com/dogshoes/map-n-zap/screenshots/wiki/square-to-wall-algorithm.png" /></p>
  <p>The robot turns to the supplied heading then goes straight until it hits an obstacle.  If it finds one, it pushes its bumper against the wall.  When the robot is finished, it returns a TaskResult Event.</p>
  <p>The CyeCom Test VB project has a good example of how to create and use check points.</p></dd>
</dl>
 
#### SetFeelingMotor Method

<dl>
  <dt>Declaration</dt>
  <dd>void SeFeelingMotor(short Motor);</dd>
  <dt>Parameters</dt>
  <dd><em>Motor</em> - Motor to feel with.  0 for the right wheel, 1 for the left, 2 for both.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method instructs the robot to move forward with a small PWM on the motors.  This can be used to lightly feel obstacles.</dd>
</dl>
 
#### CornerCalibrate Method

<dl>
  <dt>Declaration</dt>
  <dd>void CornerCalibrate(long X, long Y, double HO, short FeelWheel, float TravelTime, long SlipperySurface);</dd>
  <dt>Parameters</dt>
  <dd><em>X</em>, <em>Y</em> - Coordinates of the main wall.<br />
      <em>H0</em> - Heading of the main wall (in radians).<br />
      <em>FeelWheel</em> - Wheel to use to feel the corner.<br />
      <em>TravelTime</em> - Time to travel towards the corner wall (in seconds).<br />
      <em>SlipperySurface</em> - 1 if the corner is on a slippery surface, 0 if not.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>This method instructs the robot to calibrate against a corner.  The robot should square up to the primary wall before calibrating on the corner.  The corner calibration uses the following algorithm:</p>
  <p><img src="https://raw.github.com/dogshoes/map-n-zap/screenshots/wiki/square-to-wall-algorithm.png" /></p>
  <p>Which direction the robot turns to find the corner is determined by the <em>FeelWheel</em> parameter.  If <em>FeelWheel</em> is 0, the robot turns to the left and uses the right wheel to feel the corner.  If <em>FeelWheel</em> is 1, the robot turns to the right and uses the left wheel to feel the corner.</p>
  <p>When the robot finishes calibrating against the corner, it returns a TaskResult Event.</p>
  <p>The CyeCom Test VB project has a good example of how to create and use check points.</p></dd>
</dl>
 
#### FindHomeBase Method

<dl>
  <dt>Declaration</dt>
  <dd>void FindHomeBase(double CornerHeading, double WallHeading, long HomeBaseLocationX, long HomeBaseLocationY, long NeedToGetInFrontOfHomeBase);</dd>
  <dt>Parameters</dt>
  <dd><em>CornerHeading</em> - Heading to the corner wall (in radians).<br />
      <em>WallHeading</em> - Heading to the main wall (in radians).<br />
      <em>HomeBaseLocationX</em>, <em>HomeBaseLocationY</em> - Coordinates of the home base (in 0.1&quot; units).<br />
      <em>NeedToGetInFrontOfHomeBase</em> - 1 if the robot needs to get in front of the home base, 0 if not.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>This method instructs the robot to find the home base.  The robot should calibrate at the home base&apos;s calibration walls before trying to find the home base.  To find the home base, the robot uses the following algorithm:</p>
  <p><img src="https://raw.github.com/dogshoes/map-n-zap/screenshots/wiki/find-home-base-algorithm.png" /></p>
  <p>When the robot finishes finding the home base, it returns a TaskResult Event.</p>
  <p>The CyeCom Test VB project has a good example of how to create and use check points.</p></dd>
</dl>
 
#### SetHeadingDestination Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetHeadingDestination(double Heading, short Speed, short MotorEnable);</dd>
  <dt>Parameters</dt>
  <dd><em>Heading</em> - Heading to turn to (in radians).<br />
      <em>Speed</em> - Speed to turn with (in 0.1&quot; / s units).<br />
      <em>MotorEnable</em> - Which motors to enable while turning.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>Use this method to turn the robot.  When given this instruction, the robot moves one wheel forward and one backward until it faces the correct heading.  To control how fast the robot rotates, use the <em>Speed</em> parameter.  If you want the robot to use only one wheel when rotating, set the <em>MotorEnable</em> parameter so the correct wheel turns.</p>
  <table>
    <thead>
      <tr><th>MotorEnable Value</th><th>Wheel Enabled</th></tr>
    </thead>
    <tbody>
      <tr><td>0</td><td>Right Wheel</td></tr>
      <tr><td>1</td><td>Left Wheel</td></tr>
      <tr><td>2</td><td>Both Wheels</td></tr>
    </tbody>
  </table></dd>
</dl>
 
#### SetEnableObstacleBounce Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetEnableObstacleBounce(long Enable);</dd>
  <dt>Parameters</dt>
  <dd><em>Enable</em> - 1 If the robot should reverse motors when it hits an obstacle, 0 if not.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>When obstacle bounce is enabled on the robot, the robot will reverse the motors for a short period whenever it finds an obstacle.  This is meant to reduce the amount of wheel slipping that occurs when the robot runs into something.</dd>
</dl>
 
#### SetRAMData Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetRAMData(long Address, const VARIANT& Data);</dd>
  <dt>Parameters</dt>
  <dd><em>Address</em> - RAM address of the first memory location to change.
      <em>Data</em> - The data to be stored in RAM.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>Do not use this method.</dd>
</dl>
 
#### SetRobotOnSeconds Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetRobotOnSeconds(long Seconds);</dd>
  <dt>Parameters</dt>
  <dd><em>Seconds</em> - The number of seconds the robot has been on.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>The robot stores how many seconds it has been on.  Use this method to set that value.  When this method is used, the robot will update its stored value if the new value is greater than the value stored in the robot.  So if the robot thinks it has been on for 100 seconds and you try to set it to 50 seconds, the robot will keep the old 100 seconds value.  If the robot thinks it has been on for 100 seconds and you try to set it to 200 seconds, the robot will update its stored value.</dd>
</dl>

#### SetIntermittentBeep Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetIntermittentBeep(long On);</dd>
  <dt>Parameters</dt>
  <dd><em>On</em> - 1 if the robot should beep intermittently, 0 if not.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>Using this method, you can make the robot beep intermittently.  When this feature is enabled, the robot will beep at 1000Hz for 1&#xBD; seconds then be quiet for 1&#xBD; seconds.  This is similar to the beeping one hears when a large truck is backing up.  It can be used to warn people when the robot is near.</dd>
</dl>
 
#### AddToPosition Method

<dl>
  <dt>Declaration</dt>
  <dd>void AddToPosition(double DeltaX, double DeltaY);</dd>
  <dt>Parameters</dt>
  <dd><em>DeltaX</em>, <em>DeltaY</em> - Amounts to add to the robot&apos;s X and Y positions in 0.1&quot; units.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method is used to correct the robot&apos;s position.  When the robot receives this instruction, it will add DeltaX and DeltaY to its X and Y position.</dd>
</dl>
 
#### AddToHeading Method

<dl>
  <dt>Declaration</dt>
  <dd>void AddToHeading(double Delta);</dd>
  <dt>Parameters</dt>
  <dd><em>Delta</em> - Amount to add to the robot&apos;s heading in radians.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This method is used to correct the robot&apos;s heading.  When the robot receives this instruction, it will add <em>Delta</em> to its heading.</dd>
</dl>
 
#### SetExternalOutput Method

<dl>
  <dt>Declaration</dt>
  <dd>void SetExternalOutput(long On);</dd>
  <dt>Parameters</dt>
  <dd><em>On</em> - 1 if the external output should be turned on, 0 if it should be off.</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>Use this method to turn the robot&apos;s external output on or off.  The robot&apos;s external output is pin 7 on the [robot header].  It can sink a maximum of 0.75A, and the pin can have a maximum of +12V on it.</dd>
</dl>

#### RequestExternalInput Method

<dl>
  <dt>Declaration</dt>
  <dd>void RequestExternalInput();</dd>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Returns</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>Use this method to request the voltage level at the external input pin on the robot header.  When the robot sends the voltage level, the application will receive an ExternalInput Event containing the voltage at the external input.</dd>
</dl>
 
#### RadioLevelChange Event

<dl>
  <dt>Parameters</dt>
  <dd>float RadioLevel: Percent of last radio messages transmitted and received successfully</dd>
  <dt>Description</dt>
  <dd>The radio level is the percent of the last ten radio messages transmitted and received properly.  Whenever the radio level changes, the application receives a RadioLevelChange event.  The radio level shows the quality of the radio communication.</dd>
</dl>
 
#### BatteryLow Event

<dl>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>The robot sends this message whenever the battery has reached a critical level, and the robot is about to shut down.  When the robot sends this message there is very little energy left in the battery, and the robot probably does not have enough energy to make it back to the home base.  Whenever the battery reaches 11V, it is a good time to send the robot home to recharge.</dd>
</dl>

#### ObstacleDetected Event

<dl>
  <dt>Parameters</dt>
  <dd>short <em>RightWheel</em> - Nonzero if the right wheel detects an obstacle.<br />
      short <em>LeftWheel</em> - Nonzero if the left wheel detects an obstacle.</dd>
  <dt>Description</dt>
  <dd>The robot sends this message whenever it encounters an obstacle.  The robot reports the wheel (or wheels) that detected the obstacle.  If the right wheel detected an obstacle, <em>RightWheel</em> is nonzero.  If <em>RightWheel</em> &gt; 0 the obstacle is in front of the robot.  If <em>RightWheel</em> &lt; 0 the obstacle is in back of the robot.  If the left wheel detected an obstacle, <em>LeftWheel</em> is nonzero.  If <em>LeftWheel</em> &gt; 0 the obstacle is in front of the robot. If LeftWheel &lt; 0 the obstacle is in back of the robot.</dd>
</dl>

#### NudgeDetected Event

<dl>
  <dt>Parameters</dt>
  <dd>long <em>RightWheel</em> - 1 if right wheel was nudged, 0 if not.<br />
      long <em>LeftWheel</em> - 1 if left wheel was nudged, 0 if not.</dd>
  <dt>Description</dt>
  <dd>The robot sends this message whenever it is nudged.  The robot reports the wheel that was nudged.  If the right wheel was nudged, <em>RightWheel</em> is nonzero.  If the left wheel was nudged, <em>LeftWheel</em> is nonzero.</dd>
</dl>
 
#### NewPathSegmentRequest Event

<dl>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd><p>Whenever the robot uses up the path segments in its buffer, it sends a request to the PC for more path segments.</p>
      <p>The CyeCom Test VB project has a good example of how to create and use paths.</p></dd>
</dl>
 
#### RobotError Event

<dl>
  <dt>Parameters</dt>
  <dd>long <em>Error</em> - Error code.</dd>
  <dt>Description</dt>
  <dd>You should never see this event.</dd>
</dl>
 
#### OnHomeBase Event

<dl>
  <dt>Parameters</dt>
  <dd>short <em>OnHomeBase</em> - 1 if the robot is on the home base, 0 if not.</dd>
  <dt>Description</dt>
  <dd>The robot sends this message whenever the robot goes on or off the home base.  If the robot is on the home base, <em>OnHomeBase</em> is 1.  If the robot is off the home base, <em>OnHomeBase</em>  is 0.</dd>
</dl>
 
#### RobotStatusChange Event

<dl>
  <dt>Parameters</dt>
  <dd>long <em>X</em> - Robot&apos;s X position in 0.1&quot; units.<br />
      long <em>Y</em> - Robot&apos;s Y position in 0.1&quot; units.<br />
      double <em>Heading</em> - Robot&apos;s heading in radians.<br />
      short <em>RightVelocity</em> - Robot&apos;s right wheel velocity in 0.1&quot; / s units.<br />
      short <em>LeftVelocity</em> - Robot&apos;s left wheel velocity in 0.1&quot; / s units.<br />
      float <em>RightCurrent</em> - The current going to the robot&apos;s right motor in Amps.<br />
      float <em>LeftCurrent</em> - The current going to the robot&apos;s left motor in Amps.<br />
      float <em>BatteryVoltage</em> - The robot&apos;s battery voltage in Volts.</dd>
  <dt>Description</dt>
  <dd>This is the message the robot uses to report its position and status.  Any time the robot moves or the velocity, motor current or battery voltage changes the robot sends this message.</dd>
</dl>

#### BatteryChargingStateChange Event

<dl>
  <dt>Parameters</dt>
  <dd>short <em>State</em></dd>
  <dt>Description</dt>
  <dd><p>There are three states for charging the robot&apos;s battery.  Whenever the state changes the robot sends this message.  The following table describes the states:</p>
  <table>
    <thead>
      <tr><th>State value</th><th>Meaning</th></tr>
    </thead>
    <tbody>
      <tr><td>0</td><td>The robot is off the charger.</td></tr>
      <tr><td>1</td><td>The robot is on the charger and charging.</td></tr>
      <tr><td>2</td><td>The robot is fully charged and on the charger.</td></tr>
    </tbody>
  </table>
  </dd>
</dl>

#### UnknownMessage Event

<dl>
  <dt>Parameters</dt>
  <dd>const VARIANT FAR& <em>Buffer</em> - Contains the robot message information.</dd>
  <dt>Description</dt>
  <dd>You should never receive this message.  Whenever the PC receives a message from the robot that it doesn&apos;t know how to decode, this event is fired.  <em>Buffer</em> contains the whole robot message.</dd>
</dl>
 
#### CommStateChange Event

<dl>
  <dt>Parameters</dt>
  <dd>short <em>NewState</em></dd>
  <dt>Description</dt>
  <dd><p>There are four states for the robot communication, and when the PC changes its communication state it fires this event.  The following table describes these states:</p>
    <table>
      <thead>
        <tr><th>NewState Value</th><th>Meaning</th></tr>
      </thead>
      <tbody>
        <tr><td>0</td><td>The PC is initiating communications.</td></tr>
        <tr><td>1</td><td>The PC is acknowledging the start of communications.</td></tr>
        <tr><td>2</td><td>The PC is in an idle state with no messages to send the robot.</td></tr>
        <tr><td>3</td><td>The PC has sent a message and is waiting for the robot to acknowledge it.</td></tr>
      </tbody>
    </table>
  </dd>
</dl>

#### TaskResult Event

<dl>
  <dt>Parameters</dt>
  <dd>short <em>Result</em> - The result of the robot&apos;s last task.<br />
      long <em>X</em> - Robot&apos;s X position in 0.1&quot; units.<br />
      long <em>Y</em> - Robot&apos;s Y position in 0.1&quot; units.<br />
      double <em>Heading</em> - Robot&apos;s heading in radians.</dd>
  <dt>Description</dt>
  <dd><p>The FindHomeBase, SquareToWall and CornerCalibrate instructions return a result when complete.  The result event includes the robot&apos;s <em>X</em>, <em>Y</em> and <em>Heading</em> at the task&apos;s conclusion and the task result.  Result can have the following values:</p>
    <table>
      <thead>
        <tr><th>Result Value</th><th>Meaning</th></tr>
      </thead>
      <tbody>
        <tr><td>0</td><td>Instruction completed with no errors.</td></tr>
        <tr><td>1</td><td>The robot hit an unexpected obstacle.</td></tr>
        <tr><td>2</td><td>The robot timed out while executing the task.</td></tr>
        <tr><td>3</td><td>The robot received the stop command before completing the task.</td></tr>
        <tr><td>4</td><td>The robot was unable to complete the task.</td></tr>
      </tbody>
    </table>
  </dd>
</dl>

#### SoftwareRevNumber Event

<dl>
  <dt>Parameters</dt>
  <dd>long <em>RevNumber</em> - The robot&apos;s software rev number.</dd>
  <dt>Description</dt>
  <dd>This event is fired whenever the robot reports its software revision number.</dd>
</dl>

#### RobotOn Event

<dl>
  <dt>Parameters</dt>
  <dd>None</dd>
  <dt>Description</dt>
  <dd>This event is fired whenever the robot is turned on.</dd>
</dl>

#### RobotOnTime Event

<dl>
  <dt>Parameters</dt>
  <dd>float <em>SecondsOn</em> - The number of seconds the robot has been turned on.</dd>
  <dt>Description</dt>
  <dd>This event is fired whenever the robot reports how long it has been on.</dd>
</dl>

#### ExternalInput Event

<dl>
  <dt>Parameters</dt>
  <dd>float <em>Voltage</em> - The voltage level at the external input.</dd>
  <dt>Description</dt>
  <dd>This event is fired whenever the robot reports the voltage at its external input.</dd>
</dl>
