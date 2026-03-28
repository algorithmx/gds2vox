# A full-custom design flow and a top-down RTL-to-GDS flow for adiabatic quantum-flux-parametron logic using a commercial EDA design suite

Tomoyuki Tanaka, Christopher L. Ayala, Senior Member, IEEE, Stephen Whiteley, Eric Mlinar, Aaron Barker, Song Chen, Anton Belov, Troy Barbee III, Jamil Kawa, and Nobuyuki Yoshikawa, Senior Member, IEEE

Abstract—The adiabatic quantum-flux-parametron (AQFP) circuit is a superconductor digital logic family with extremely low power consumption. It consumes five orders less power than the state-of-the-art CMOS circuits and three orders of magnitude less power than RSFQ circuits, another competing digital superconductor technology. The computing resources required by society are increasing every year, and the AQFP circuit is a strong candidate for the next generation of computers. In previous research, a 4-bit MANA microprocessor and a 16- bit Kogge-Stone adder using AQFP logic were designed and demonstrated. These circuits were designed almost by hand, and the development environment needs to be improved to implement AQFP circuits for practical applications. So, we used Synopsys EDA tools typically used for CMOS design to create a fullcustom design flow for logic cell design and a top-down flow to design combinational logic circuits automatically. We integrated a circuit design editor with simulation and verification tools for the full-custom design flow. For the top-down flow, we created an environment that automatically performs logic synthesis, path balancing, cell placement, and signal and excitation routing. 1024- bit adders with more than two million Josephson junctions (JJs) have been successfully designed.

Index Terms—Superconductor digital circuit, adiabatic quantum-flux-parametron, synthesis, top-down design, fullcustom design

# I. INTRODUCTION

HE amount of data handled by humankind is increasing T every year. The data center which provides services such

This research is supported by the Office of the Director of National Intelligence (ODNI), Intelligence Advanced Research Projects Activity (IARPA) via the U. S. Army Research Office grant W-911-NF-17-9-00001.

Tomoyuki Tanaka is the correspond author with the Department of Electrical and Computer Engineering, Yokohama National University, Hodogaya, Yokohama 240-8501, Japan (e-mail: [tanaka-tomoyukiwy@ynu.jp](mailto:tanaka-tomoyukiwy@ynu.jp)). Christopher Lawrence Ayala is with the Institute of Advanced Sciences, Yokohama National University, Hodogaya, Yokohama 240- 8501, Japan (e-mail: [ayala-christopher-pz@ynu.ac.jp](mailto:ayala-christopher-pz@ynu.ac.jp)). Nobuyuki Yoshikawa is with the Institute of Advanced Sciences, Yokohama National University, Hodogaya, Yokohama 240-8501, Japan, and also with the Department of Electrical and Computer Engineering, Yokohama National University, Hodogaya, Yokohama 240-8501, Japan (e-mail: [nyoshi@ynu.ac.jp](mailto:nyoshi@ynu.ac.jp)). Stephen Whiteley, Eric Mlinar, Aaron Barker, Song Chen, Anton Belov, Troy Barbee III, and Jamil Kawa are with Synopsys Inc., 690 East Middlefield Rd., Mountain View, California, 94043-4010, USA (e-mail: Stephen.Whiteley $@$ synopsys.com, Eric.Mlinar $@$ synopsys.com, [song@synopsys.com](mailto:song@synopsys.com), Aaron.Barker $@$ synopsys.com, Anton.Belov $@$ synopsys.com, [Troy.BarbeeIII@synopsys.com](mailto:Troy.BarbeeIII@synopsys.com), and [Jamil.Kawa@synopsys.com](mailto:Jamil.Kawa@synopsys.com)).

as internet commerce and video streaming services has a market share that is expected to increase by 615.96 billion USD from 2020 to 2025, and the market’s growth momentum will accelerate at a compound annual growth rate of $2 1 . 9 8 %$ \[1\]. This growth means that data centers will deploy many more computers, and one projection predicts that data centers will consume $8 %$ of the earth’s electricity in 2030 \[2\]. The information society faces the problem of power consumption. We have been working on the realization of next-generation computers, focusing on adiabatic quantumflux-parametron (AQFP) circuits. This technology is an even more energy-efficient logic family among the superconductor logic families available, consuming $1 / 1 0 0 0 0 0$ of the energy of CMOS \[3\]–\[5\].

Various circuits have been designed and demonstrated using AQFP circuits. Examples of large-scale circuits include the 4- bit microprocessor MANA and a 16-bit Kogge-Stone adder \[6\], \[7\]. These circuits are designed primarily by hand, which requires a long time. To use AQFP circuits in practical applications, even larger designs with more complexity are needed, and thus the circuit design environment must be improved.

There have been reports on the construction of semi-custom design flows for AQFP circuits \[8\] and methods for efficient placement of standard cell designs \[9\]–\[11\]. This time, we report on the construction of a highly integrated full-custom design flow and a top-down design flow that outputs GDS from RTL in a fully automated manner, using Synopsys tools.

The following sections are organized into three parts that explain the distinctive enabling features of the top-down design flow. First, Section II discusses building a full-custom design environment for designing cell libraries and digital circuits. This includes adding support for inductor annotationrecognition, introduction of a transformer circuit primitive, even-odd logic cells, normalization of cell heights, inclusion of LC ladder models of the microwave AC power-clock lines, and characterization of cell dependent driving strengths. Through the above, a proper cell library compatible with the topdown design flow and chip-level verification can be developed. Next,section III discusses how to automatically design circuits using the designed cell libraries and the quality-of-results (QoR) of the generated circuits. This still mostly leverages the semiconductor-based proprietary algorithms in Synopsys Fusion Compiler but with highly customized operation using TCL scripting to support the following: (1) placement of cells along rows excited by their appropriate clock phase, (2) handling of even-odd placement of cells, (3) constraining possible interconnect routes based on cell-dependent driving strengths, (4) handling of multi-level fan-out trees, and (5) creating the final AC/DC meandering power-clock network. Finally, Section IV concludes the paper along with final thoughts for future development.

# II. FULL-CUSTOM ENVIRONMENT SETUP AND CELL LIBRARY DEVELOPMENT

# A. Full-custom setup

We have created an environment that allows designers to design custom AQFP circuits on a schematic layout editor known as Synopsys Custom Compiler. This tool is integrated with an analog/digital simulator and layout verification tool.

For analog simulation, PrimeSim HSPICE is used \[12\]. Compared to the previously used superconductor circuit analog simulators such as jsim \[13\], JoSIM \[14\], and WRSpice, it is a user-friendly simulator because it can use a variety of configurable voltage sources and can interactively set up simulation from the circuit design window \[15\]. It is also available to simulate circuits with sweeping parameters. This feature is convenient for checking the robustness of the designed circuit against fabrication parameter spread. Digital simulation is also available through PrimeSim XA (mixed signal mode) by invoking the SystemVerilog views developed for each AQFP logic cell.

We set up the layout versus schematic (LVS) on Custom Compiler for the layout verification tool. It is of great interest to circuit designers to know whether the circuit layout they have created correctly corresponds to a specified schematic. This checking is done carefully, but a minor design error can lead to a large failure \[16\]. LVS performs a mechanical comparison of the circuit layout and schematic, and plays a vital role in circuit design.

An AQFP circuit has a lot of magnetic coupling with single inductances spanning across multiple layers, which presented some challenges in making LVS possible. To solve these challenges, we modified the layout and schematic expression. We have added an inductance annotation layer to the layout. This virtual layer exists only in the layout editor, like a pin layer. This layer tags the metal layer to help the LVS tool identify the physical inductor structure. The inductance annotation layer can be seen in the dotted line box in figure 1. The annotation layer is used to tag the transformer as well through its corresponding primary and secondary inductors. Because there is no physical connection between the primary and secondary inductors of the transformer, normally this makes it difficult to extract the netlist correctly. The same problem also exists in the schematic. On the layout, two inductances are combined and recognized as a transformer. We also introduce a transformer as an individual cell on the schematic so that the LVS engine can propagate through the netlist successfully.

![](https://ynu.repo.nii.ac.jp/record/2000102/files/images/99050ea83855566c83635a770b95df6f9dbed82f728d0150640e63d3729594e8.jpg)

Fig. 1. Layout view of the buffer gate. ‘A’ is the data input, ‘Q’ is the data output, ‘ACL’ and ‘ACR’ are the left/right AC power-clock ports, and ‘DCL’ and ‘DCR’ are the left/right DC offset ports. The virtual GND lines for LVS in the standard cell design of the AQFP circuit are located below DCL and DCR. Blue rectangles in the dotted line box (I) and (II) are examples of using the inductance annotation layers for LVS. (I) indicates the primary inductor of the transformer and (II) indicates the individual inductance $L \_ { 1 }$ .

Our LVS tool currently supports checking the topology of graphs extracted from the schematic and layout. Figures 1 and 2 show the schematic and layout of the buffer gate of the AQFP, and LVS has verified the equivalence of these two. When the circuit is verified to be equivalent, the notification shown in listing 1 is obtained. LVS is available not only for the cell designed under the full-custom flow but also for larger circuits designed such as those built from the standard cell library. Inductor parameter checks are normally done via simple sheet inductance calculations which are not suitable for the complex multi-layer inductances that the AQFP has. Integration with a 3D solver such as STAR or InductEx \[16\] is necessary and will be in consideration in the future.

These developments have made designing AQFP circuits much more convenient than before. We used this environment to create cell libraries for the RTL-to-GDS flow of AQFP circuits.

![](https://ynu.repo.nii.ac.jp/record/2000102/files/images/3cdc6cd81a955e559712da4cf76ee4349f7d0d0db575fa4e1e10737d5068f69b.jpg)

Fig. 2. Schematic of an AQFP circuit. $L \_ { i n } = 1 . 6 7 \\mathrm { p H }$ , $L \_ { 1 } = L \_ { 2 } = 1 . 4 2 \\mathrm { p H }$ , $L \_ { x } = 5 . 1 9 \\mathrm { p H }$ , $L \_ { d } = 5 . 1 7 \\mathrm { p H }$ , $L \_ { p } = 8 . 3 9 \\mathrm { p H }$ , $L \_ { s } = 3 0 . 9 \\mathrm { p H }$ , $\\boldsymbol { C } \_ { L } =$ $C \_ { R } = 2 . 9 0 \\mathrm { f F }$ , $k \_ { x 1 } = k \_ { x 2 } = - 0 . 2 2$ , $k \_ { d 1 } = k \_ { d 2 } = - 0 . 1 4$ , $k \_ { t r } = 0 . 4 9$ and critical current of $J \_ { 1 }$ and $J \_ { 2 }$ are $5 0 \\mathrm { A }$ . Parasitic couplings are omitted in this figure.

![](https://ynu.repo.nii.ac.jp/record/2000102/files/images/7911ebacb5a46d190a846e929f56b48d37de1d5cc7dbed465afea2ed7432b5a8.jpg)

Listing 1. LVS execution log. It shows the results of comparing the netlist extracted from schematic and layout. The last line’s “bf $\\cdot = - \ \\mathrm { b f r } ^ { 3 }$ indicates that two netlists are matched.

# B. Cell library development

We have designed a standard cell library for the MIT Lincoln Laboratory SFQ5ee process \[17\] for automated design flows. The critical current density of the Josephson junction (JJ) is $1 0 0 \\mathrm { A } / \\mathrm { m } ^ { 2 }$ , and it has eight superconductor Nb layers available for circuit design \[18\]. The basic structure of the cell follows previous studies with some improvements to enable the previously mentioned verification flows \[19\].

We prepared two types of cells with the same function: an “odd” cell and an “even” cell, which is a mirrored image of the odd cell. The clocking of the AQFP circuit uses a method called 4-phase clocking \[20\], in which the DC bias current and two AC currents with phase differences of 90 degrees are wired in a meander pattern. Therefore, the DC bias current flows from the left for cells excited by an odd-numbered phase and from the right for cells excited by even-numbered phases. Some gates, such as AND/OR gates, have a specific direction for DC bias currents due to the asymmetry of the AQFP circuit inductance in the constant cells needed to perform AND/OR. To treat this problem previously, the designer must manually turn the cell when they placed these gates in evennumbered positions. We decided to add the even cells initially flipped over to the standard cell library. Figure 3 shows AQFP AND/OR full-adder circuit. Cells placed on phases $\\phi \_ { 2 } , \\phi \_ { 4 }$ receive DC from right to left, and thus “even” cells are chosen from the cell library. “Odd” cells are chosen for phases $\\phi \_ { 1 } , \\phi \_ { 3 }$ . Making these odd/even cells explicitly available simplifies the modifications needed to obtain a correct placement.

AQFP circuits also have the problem of low circuit drive power, which is a major obstacle for long internal wiring and large branches/splitters. A circuit called a booster can solve this problem. Since it can reduce circuit latency and area. A four-branch cell using the booster and a long-distance wiring cell are included in the cell library. Further, cells are individually characterized to identify the maximum interconnect length they can drive. This information is included in a Liberty file that describes the driving strength of each cell for use in the top-down design flow.

The larger the circuit, the more the effect of signal delay time needs to be considered. Since AQFP circuits have logic gates connected in a daisy chain to the clock (excitation current), attention must be paid to the clock delay time. The wiring which provides the excitation current is changed from a simple inductor model to an LC ladder model \[21\]. The excitation current overlaps the inductance of the SQUID part of the AQFP circuit. Therefore, there are both magnetic, and capacitive coupling effects. It is now possible to evaluate the excitation timing discrepancy due to the propagation delay of the excitation current.

# III. AQFP RTL-TO-GDS FLOW

# A. Overview of top-down flow

Cell placement and routing are done within Synopsys’s framework of the Fusion Compiler system. The tool set is highly customizable through TCL scripting, with a very flexible and complete interface to the design database. Our AQFP flow consists of a master script, which calls subsidiary scripts to perform the various tasks, from library compilation through synthesis, formality checking, place and route, and documentation. Figure 4 shows a rough flowchart of this topdown flow.

Initially, technology mapping to the AQFP library is performed. Synthesis uses abstract cells that avoid issues particular to AQFP, such as using a multi-phase clock, so mapping to the “real” library cells is required. Once mapped, the next operation is path balancing, ensuring that the combinational cells’ inputs originate from the same logic depth within a pipeline. This process involves adding AQFP buffer cells into the design, generally in large numbers. As a by-product, all combinational cells are assigned a logic level number, starting from one at the beginning of each pipeline state.

![](https://ynu.repo.nii.ac.jp/record/2000102/files/images/b7d760f4b4733baaced94f16458dd414f43af0a5dd3b8718f4c1b971812a5863.jpg)

Fig. 3. Schematic of AQFP AND/OR full adder. Two AC lines and one DC line are wired in a meander shape like this figure. The region of routing and logic cells are placed alternately. The buffer gate depicted by the dashed line is inserted during the path-balancing process. “Even” cells are used which belong to $\\phi \_ { 2 } , \\phi \_ { 4 }$ .

A floor plan for the design is generated from the perlevel gate counts and externally-set variables. This assembles the cell placements into rows, where each logic level has a corresponding cell row, starting from the top. A fixed-height wiring channel separates the rows. As a consequence of path balancing, all routes will connect adjacent rows, like figure 3. Cell placement and routing are usually done within this floor plan, minimizing a cost function that depends heavily on the total wire length. The routing flow is timing dependent and can compensate for timing errors by adding buffering or adjusting path length. Our flow uses four physical routing layers and horizontal and vertical strip passive transmission lines. These lines have a known delay proportional to distance. Clock delay is obtained from cell clock terminal placement, as the clocking routes are predictable from the floor plan. Again, the delay is proportional to the distance along the clock lines from a reference point.

Once placement and routing are complete, the GDS layout file and a QoR report are generated. The report identifies possible DRC errors and timing violations. In a typical design, there are often congestion points where routing effectively fails.

# B. Quality of result

Implementation results are shown in table I and figure 5. We compiled a set of ISCAS-85 benchmarks \[22\] and multibit adders to compare with a previous study, ASAP \[9\]. Among the ISCAS-85 benchmarks, the C6288 circuit (a $1 6 \\times 1 6$ array multiplier comprising half-adders and full-adders) yielded the largest JJ count at over 220k JJs. To investigate the scaling limitations of the tool, we included a simple, parameterized multi-bit adder with data word sizes ranging from 8-bit to 1024-bit. The comparison results are not completely fair because of the different cell libraries and different hardware used to compute the results, but nonetheless we can gain some insight on the differences between the approaches. Clearly, ASAP is superior in terms of execution speed. The overall JJ usage (less JJs is better) is also superior in ASAP as its usage is slightly better for some benchmarks, and much better in others, particularly the C6288 benchmark. One explanation for this is that ASAP was built from the ground up to support AQFP logic specifically. The RTL-to-GDS flow in this study still uses algorithms made for semiconductor circuits but with customized tool control via TCL scripting. For example, ASAP has a more proper treatment of AQFP buffer insertion and optimization (retiming). While buffer insertion is implemented in this study, it was not optimized to the extent ASAP was. Given that buffering can contribute to more than $90 %$ of the JJs of an AQFP circuit \[8\], the lack of extensive buffering optimization can explain why the JJ usage is higher in this study.

![](https://ynu.repo.nii.ac.jp/record/2000102/files/images/44818346a2803d4db0d943bb6ce146c41e897bb3daecf71a2f031a1dffb62554.jpg)

Fig. 4. Two files are prepared: a Makefile and an HDL file describing the circuit to be designed. The Makefile contains the binary path and the module name, and the top-down flow begins by executing the Makefile with the “make” command.

However, our tool has successfully synthesized much larger circuits than ASAP. It consistently demonstrated its capability to realize designs in the range of 100k JJs to over one million JJs. The largest circuit successfully designed is a 1024-bit adder with two million JJs. The design took two days on a server with 1024 GB of memory in the cloud. Further, the internals of the RTL-to-GDS engine is shared between RSFQ and AQFP logic. The only difference is the customization of the flow through scripting. ASAP only supports AQFP logic. Lastly, the top-down design flow is well-integrated with the full-custom flow which provides a seamless user experience compared to the standalone flow available via ASAP.

TABLE I COMPARISON OF PLACEMENT RESULTS BETWEEN ASAP \[9\] AND PROPOSAL.

|     |     |     |     |     |
| --- | --- | --- | --- | --- |
|  | Proposal | ASAP |
| Name | #JJs | time (s) | #JJs | time (s) |
| C17 | 72 | 35 | 50 | 9 |
| C432 | 3958 | 193 | 2474 | 26 |
| C499 | 6656 | 238 | 5046 | 41 |
| C880 | 7546 | 363 | 6480 | 55 |
| C1355 | 6584 | 333 | 4918 | 42 |
| C1908 | 10112 | 557 | 5680 | 60 |
| C2670 | 16258 | 570 | 7884 | 81 |
| C3540 | 20520 | 973 | 17420 | 95 |
| C5315 | 31352 | 1326 | 29454 | 374 |
| C6288 | 220428 | 6383 | 49394 | 158 |
| C7552 | 35066 | 1246 | 33530 | 591 |
| 8-bit adder | 1072 | 288 |  |  |
| 16-bit adder | 2966 | 252 |  |  |
| 32-bit adder | 8028 | 936 |  |  |
| 64-bit adder | 20636 | 2124 |  |  |
| 128-bit adder | 53290 | 4608 |  |  |
| 512-bit adder | 567616 | 49536 |  |  |
| 1024-bit adder | 2275472 | 187200 |  |  |

![](https://ynu.repo.nii.ac.jp/record/2000102/files/images/993a1e58591723d442521c571785c0660ccd826121eada1e3e7fe60f298e0ac8.jpg)

Fig. 5. Plot of the number of JJs vs. execution time. ASAP in the previous study is superior in execution time. However, our method successfully designs much larger circuits.

# C. Discussion

During this study, the following was elucidated in regard to the characteristics of AQFP circuits compared to the conventional RSFQ circuits from perspective of RTL-to-GDS challenges.

In AQFP logic, the gates that make up the architectural latches are also clocked by the global excitation current \[23\]. These latches are composed of multiple cells and thus require multiple clock phases. It is difficult to resolve the timing of the combinational logic with architectural latch macros composed of multiple gates, so sequential circuits cannot be automatically synthesized at this moment. The quantum-fluxparametron latch (QFPL) is an AQFP-compatible latch without a feedback path, but it requires an additional control line \[24\] and still requires additional logic gates to interface with it. In addition, there have not been many reports of sequential circuit design using AQFP circuits. Methodologies have been proposed in \[25\], \[26\], but it still remains unclear how to properly automate the physical placement of the architectural latches together with the combinational logic, which all can influence the spacing between logic rows and apply even more interconnect constraints on a heavily constrained problem (interconnect length limitation).

In comparison, RSFQ logic has a high degree of freedom with the clock, making it easy to design complex circuits and cells with internal states. However, the overall number of JJs in the circuit increases because of the need for active JJ circuits to distribute the clock. Also, RSFQ logic tends to have more JJs per cell compared to AQFP logic \[27\]. Thus, synthesis flows for RSFQ logic can more easily approach higher JJ counts for the above reasons, especially because the lower cell count (with more JJs per cell) reduces the computation/memory load for the RTL-to-GDS flow when compared to AQFP logic.

AQFP physical synthesis is hindered by a more heavily constrained placement flow as cells cannot be placed on any arbitrary row, but only on a row that provides the required clock phase it needs to be excited by. For example, an AQFP cell that must be excited by $\\phi \_ { 2 }$ must be placed only on $\\phi \_ { 2 }$ equivalent rows in 4-phase clocking. This constrains the placement of the cell to just $2 5 %$ of the rows available for a given circuit design which may be challenging for a placer to find a good solution.

RSFQ circuits allow transmission over long distances using passive transmission lines (PTLs) \[28\]. AQFP circuits use buffers as repeaters to transmit across long distances, which increases latency and creates more constraints on the placeand-route solution because the repeaters themselves also require a power-clock. This can be partially mitigated by the aforementioned boosters in Section II. Another approach is to convert the AQFP signal to SFQ pulses to enable ballistic propagation using PTLs. However, the energy consumption of the RSFQ circuit to support this is 1000 times higher than that of the AQFP circuit, limiting its adaptability \[29\]. An intensive trade-off analysis needs to be conducted to determine what is the most suitable strategy.

Fewer JJs are required to perform arithmetic operations in AQFP logic. This is because it intrinsically uses majority logic as the basis of logic computation. Majority logic has been shown to be much more efficient for arithmetic \[30\], \[31\]. That is not to say that RSFQ logic cannot do majority logic, but the implementation of a 3-input majority gate (MAJ3) in RSFQ logic requires 23 JJs \[32\], while the MAJ3 in AQFP logic requires only 6 JJs \[33\].

# IV. CONCLUSION

We developed full-custom and top-down design flows using Synopsys EDA tools for AQFP circuits. The full-custom flow is integrated with simulation and verification tools such as analog/digital simulators and LVS. This provides an improved design efficiency and user experience.

The top-down flow is the first attempt to build a tool that fully automates the design from RTL to physical information that can be taped out. This is the first successful design of AQFP circuits exceeding millions of JJs.

The next steps for this work include the following: (1) enable circuit parameter verification of complex inductor structures by integrating 3D solvers into the LVS flow, (2) provide an easy way to adjust optimization constraints such as relaxing interconnect constraints or area constraints, and (3) provide support for novel clocking methodologies such as power-divider clocking \[34\] and delay-line clocking \[35\] as they may provide substantial opportunities to reduce latency and buffering \[36\], \[37\].

# REFERENCES

\[1\] “Data center market by component and geography - forecast and analysis 2022-2026,” [https://www.technavio.com/report/](https://www.technavio.com/report/) data-center-market-industry-analysis.

\[2\] N. Jones, “How to stop data centres from gobbling up the world’s electricity,” Nature, vol. 561, no. 7722, pp. 163–167, 2018.

\[3\] D. S. Holmes, A. L. Ripple, and M. A. Manheimer, “Energyefficient superconducting computingpower budgets and requirements,” IEEE Transactions on Applied Superconductivity, vol. 23, no. 3, pp. 1 701 610–1 701 610, 2013.

\[4\] N. Takeuchi, D. Ozawa, Y. Yamanashi, and N. Yoshikawa, “An adiabatic quantum flux parametron as an ultra-low-power logic device,” Superconductor Science and Technology, vol. 26, no. 3, p. 035010, jan 2013.

\[5\] N. Takeuchi, T. Yamae, C. L. Ayala, H. Suzuki, and N. Yoshikawa, “An adiabatic superconductor 8-bit adder with 24kBT energy dissipation per junction,” Appl. Phys. Lett., vol. 114, no. 4, p. 042602, Jan. 2019.

\[6\] C. L. Ayala, T. Tanaka, R. Saito, M. Nozoe, N. Takeuchi, and N. Yoshikawa, “MANA: A monolithic adiabatic integration architecture microprocessor using 1.4-zj/op unshunted superconductor josephson junction devices,” IEEE J. Solid-State Circuits, vol. 56, no. 4, pp. 1152–1165, Apr. 2021.

\[7\] T. Tanaka, C. L. Ayala, and N. Yoshikawa, “A 16-bit parallel prefix carry Look-Ahead Kogge-Stone adder implemented in adiabatic Quantum-Flux-Parametron logic,” IEICE Transactions on Electronics, vol. E105.C, no. 6, pp. 270–276, Jun. 2022.

\[8\] C. L. Ayala, R. Saito, T. Tanaka, O. Chen, N. Takeuchi, Y. He, and N. Yoshikawa, “A semi-custom design methodology and environment for implementing superconductor adiabatic quantum-flux-parametron microprocessors,” Supercond. Sci. Technol., vol. 33, no. 5, p. 054006, Mar. 2020.

\[9\] Y.-C. Chang, H. Li, O. Chen, Y. Wang, N. Yoshikawa, and T.-Y. Ho, “ASAP: an analytical strategy for AQFP placement,” in Proceedings of the 39th International Conference on Computer-Aided Design, ser. ICCAD ’20, no. Article 134. New York, NY, USA: Association for Computing Machinery, Nov. 2020, pp. 1–7.

\[10\] T. Tanaka, C. L. Ayala, Q. Xu, R. Saito, and N. Yoshikawa, “Fabrication of adiabatic quantum-flux-parametron integrated circuits using an automatic placement tool based on genetic algorithms,” IEEE Transactions on Applied Superconductivity, vol. 29, no. 5, pp. 1–6, Aug 2019.

\[11\] Y. Murai, C. L. Ayala, N. Takeuchi, Y. Yamanashi, and N. Yoshikawa, “Development and demonstration of routing and placement eda tools for large-scale adiabatic quantum-flux-parametron circuits,” IEEE Transactions on Applied Superconductivity, vol. 27, no. 6, pp. 1–9, Sep. 2017.

\[12\] S. C. Lo, A. J. Barker, S. R. Whiteley, E. Mlinar, J. Chen, D. Wu, and K. Singhal, “Simulation methodology for timing analysis and design optimization in digital superconducting electronics,” in $2 0 2 2 2 3 r d$ International Symposium on Quality Electronic Design (ISQED), Apr. 2022, pp. 33–38.

\[13\] E. S. Fang and T. Van Duzer, “A josephson integrated circuit simulator (JSIM) for superconductive electronics application,” in Extended Abstracts of Int. Superconductivity Electronics Conf., Jun. 1989, pp. 407–410.

\[14\] J. A. Delport, K. Jackman, P. l. Roux, and C. J. Fourie, “JoSIM— Superconductor SPICE simulator,” IEEE Trans. Appl. Supercond., vol. 29, no. 5, pp. 1–5, Aug. 2019.

\[15\] R. Freeman, J. Kawa, and K. Singhal, “Synopsys journey to enable tcad and eda tools for superconducting electronics,” [https://www.synopsys.com/content/dam/synopsys/solutions/documents/](https://www.synopsys.com/content/dam/synopsys/solutions/documents/) gomac-synopsys-supertools-paper.pdf, 2020.

\[16\] C. J. Fourie, “Full-gate verification of superconducting integrated circuit layouts with inductex,” IEEE Transactions on Applied Superconductivity, vol. 25, no. 1, pp. 1–9, 2015.

\[17\] S. K. Tolpygo, V. Bolkhovsky, T. J. Weir, A. Wynn, D. E. Oates, L. M. Johnson, and M. A. Gouker, “Advanced fabrication processes for superconducting very large-scale integrated circuits,” IEEE Transactions on Applied Superconductivity, vol. 26, no. 3, pp. 1–10, 2016.

\[18\] MIT LL 100 µA/µm2 Superconductor Electronics Fabrication Process SFQ5ee 1.3, Massachusetts Institute of Technology, May 2021.

\[19\] Y. He, C. L. Ayala, N. Takeuchi, T. Yamae, Y. Hironaka, A. Sahu, V. Gupta, A. Talalaevskii, D. Gupta, and N. Yoshikawa, “A compact AQFP logic cell design using an 8-metal layer superconductor process,” Supercond. Sci. Technol., vol. 33, no. 3, p. 035010, Feb. 2020.

\[20\] N. Takeuchi, S. Nagasawa, F. China, T. Ando, M. Hidaka, Y. Yamanashi, and N. Yoshikawa, “Adiabatic quantum-flux-parametron cell library designed using a 10 ka cm-2 niobium fabrication process,” Supercond. Sci. Technol., vol. 30, no. 3, p. 035002, Mar. 2017.

\[21\] N. Takeuchi, H. Suzuki, C. J. Fourie, and N. Yoshikawa, “Impedance design of excitation lines in adiabatic Quantum-Flux-Parametron logic using InductEx,” IEEE Trans. Appl. Supercond., vol. 31, no. 5, pp. 1–5, Aug. 2021.

\[22\] M. C. Hansen, H. Yalcin, and J. P. Hayes, “Unveiling the ISCAS85 benchmarks: a case study in reverse engineering,” IEEE Des. Test Comput., vol. 16, no. 3, pp. 72–80, Jul. 1999.

\[23\] N. Tsuji, N. Takeuchi, Y. Yamanashi, T. Ortlepp, and N. Yoshikawa, “Majority Gate-Based feedback latches for adiabatic quantum flux parametron logic,” IEICE Transactions on Electronics, vol. E99.C, no. 6, pp. 710–716, 2016.

\[24\] N. Tsuji, N. Takeuchi, T. Narama, T. Ortlepp, Y. Yamanashi, and N. Yoshikawa, “Magnetically coupled quantum-flux-latch with wide operation margins,” Supercond. Sci. Technol., vol. 28, no. 11, p. 115013, Sep. 2015.

\[25\] T. Yamae, N. Takeuchi, and N. Yoshikawa, “Binary counters using adiabatic Quantum-Flux-Parametron logic,” IEEE Trans. Appl. Supercond., vol. 31, no. 2, pp. 1–5, Mar. 2021.

\[26\] R. Saito, C. L. Ayala, O. Chen, T. Tanaka, T. Tamura, and N. Yoshikawa, “Logic synthesis of sequential logic circuits for adiabatic Quantum-FluxParametron logic,” IEEE Trans. Appl. Supercond., vol. 31, no. 5, pp. 1–5, Aug. 2021.

\[27\] S. S. Meher, J. Ravi, M. E. C¸ elik, S. Miller, A. Sahu, A. Talalaevskii, and A. Inamdar, “Superconductor standard cell library for advanced EDA design,” IEEE Trans. Appl. Supercond., vol. 31, no. 5, pp. 1–7, Aug. 2021.

\[28\] Y. Hashimoto, S. Yorozu, Y. Kameda, and V. K. Semenov, “A design approach to passive interconnects for single flux quantum logic circuits,” IEEE Trans. Appl. Supercond., vol. 13, no. 2, pp. 535–538, Jun. 2003.

\[29\] Y. Yamazaki, N. Takeuchi, and N. Yoshikawa, “A compact interface between adiabatic Quantum-Flux-Parametron and rapid Single-FluxQuantum circuits,” IEEE Trans. Appl. Supercond., vol. 31, no. 5, pp. 1–5, Aug. 2021.

\[30\] C. L. Ayala, N. Takeuchi, Y. Yamanashi, T. Ortlepp, and N. Yoshikawa, “Majority-logic-optimized parallel prefix carry look-ahead adder families using adiabatic quantum-flux-parametron logic,” IEEE Transactions on Applied Superconductivity, vol. 27, no. 4, pp. 1–7, June 2017.

\[31\] L. Amaru, P.-E. Gaillardon, A. Chattopadhyay, and G. De Micheli, “A sound and complete axiomatization of majority- $^ { \\circ } n$ logic,” IEEE Trans. Comput., vol. 65, no. 9, pp. 2889–2895, Sep. 2016.

\[32\] H. Cong, M. Li, and M. Pedram, “An 8-b multiplier using singlestage full adder cell in single-flux-quantum circuit technology,” IEEE Transactions on Applied Superconductivity, vol. 31, no. 6, pp. 1–10, 2021.

\[33\] N. Takeuchi, Y. Yamanashi, and N. Yoshikawa, “Adiabatic quantumflux-parametron cell library adopting minimalist design,” J. Appl. Phys., vol. 117, no. 17, p. 173912, May 2015.

\[34\] Y. He, N. Takeuchi, and N. Yoshikawa, “Low-latency power-dividing clocking scheme for adiabatic quantum-flux-parametron logic,” Appl. Phys. Lett., vol. 116, no. 18, p. 182602, May 2020.

\[35\] N. Takeuchi, M. Nozoe, Y. He, and N. Yoshikawa, “Low-latency adiabatic superconductor logic using delay-line clocking,” Appl. Phys. Lett., vol. 115, no. 7, p. 072601, Aug. 2019.

\[36\] R. Saito, C. L. Ayala, and N. Yoshikawa, “Buffer reduction via N-Phase clocking in adiabatic Quantum-Flux-Parametron benchmark circuits,” IEEE Trans. Appl. Supercond., vol. 31, no. 6, pp. 1–8, Sep. 2021.

\[37\] T. Yamae, N. Takeuchi, and N. Yoshikawa, “Adiabatic quantum-fluxparametron with delay-line clocking: logic gate demonstration and phase skipping operation,” Supercond. Sci. Technol., vol. 34, no. 12, p. 125002, Oct. 2021.