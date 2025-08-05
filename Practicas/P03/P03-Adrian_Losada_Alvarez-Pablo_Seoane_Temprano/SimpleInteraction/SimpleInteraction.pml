<?xml version="1.0" encoding="UTF-8" ?>
<Package name="SimpleInteraction" format_version="5">
    <Manifest src="manifest.xml" />
    <BehaviorDescriptions>
        <BehaviorDescription name="behavior" src="behavior_1" xar="behavior.xar" />
    </BehaviorDescriptions>
    <Dialogs>
        <Dialog name="NegativeResponse" src="NegativeResponse/NegativeResponse.dlg" />
        <Dialog name="PositiveResponse" src="PositiveResponse/PositiveResponse.dlg" />
        <Dialog name="DespedidaNoFinal" src="DespedidaNoFinal/DespedidaNoFinal.dlg" />
    </Dialogs>
    <Resources />
    <Topics>
        <Topic name="NegativeResponse_enu" src="NegativeResponse/NegativeResponse_enu.top" topicName="NegativeResponse" language="en_US" nuance="enu" />
        <Topic name="NegativeResponse_spe" src="NegativeResponse/NegativeResponse_spe.top" topicName="NegativeResponse" language="es_ES" nuance="spe" />
        <Topic name="PositiveResponse_enu" src="PositiveResponse/PositiveResponse_enu.top" topicName="PositiveResponse" language="en_US" nuance="enu" />
        <Topic name="PositiveResponse_spe" src="PositiveResponse/PositiveResponse_spe.top" topicName="PositiveResponse" language="es_ES" nuance="spe" />
        <Topic name="DespedidaNoFinal_enu" src="DespedidaNoFinal/DespedidaNoFinal_enu.top" topicName="DespedidaNoFinal" language="en_US" nuance="enu" />
        <Topic name="DespedidaNoFinal_spe" src="DespedidaNoFinal/DespedidaNoFinal_spe.top" topicName="DespedidaNoFinal" language="es_ES" nuance="spe" />
    </Topics>
    <IgnoredPaths />
    <Translations auto-fill="en_US">
        <Translation name="translation_en_US" src="translations/translation_en_US.ts" language="en_US" />
        <Translation name="translation_es_ES" src="translations/translation_es_ES.ts" language="es_ES" />
    </Translations>
</Package>
